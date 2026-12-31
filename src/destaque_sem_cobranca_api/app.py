"""API HTTP da destaque-sem-cobranca-api.

Superfície pequena e auditável: consulta de destaque sem recolhimento,
regra com fonte, mudanças para polling, webhook assinado de mudança,
cache com ETag e auditoria só com contagens. Sem banco e sem dado
pessoal persistido. Não substitui orientação fiscal.
"""

from __future__ import annotations

import hashlib
import json
import logging
import time
import uuid
from collections import Counter, defaultdict, deque
from typing import Any

from fastapi import FastAPI, Query, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

from .config import Config
from .core.cache import CacheTTL
from .core.dados import carregar_frescor, carregar_regra
from .core.destaque import (
    DOCUMENTOS,
    REGIMES,
    VERSAO_DADOS,
    ErroDeEntrada,
    consultar,
    entrada_de_dict,
    mudancas_desde,
)
from .core.webhook import EVENTOS, RegistroWebhooks, entregar, montar_evento

logger = logging.getLogger("destaque_sem_cobranca_api.auditoria")

DESCRICAO = (
    "Recebe regime, documento, data de emissão, valor base, redutor e se o "
    "sistema cobra o destaque no caixa, e devolve CBS e IBS destacados, "
    "recolhimento devido, erro de caixa e fonte. Recorte declarado: janeiro "
    "e fevereiro de 2027, destaque de teste sem recolhimento até 28/02/2027, "
    "com redutores informados por quem chama e exceção do Simples puro "
    "(RFB/CGIBS, 24 a 28/12/2026). Fora do período, null com motivo. "
    "Não substitui orientação fiscal."
)


class ConsultaEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    regime: str = Field(examples=["lucro_presumido"], description=f"Um de: {', '.join(REGIMES)}")
    documento: str = Field(examples=["nfe_55"], description=f"Um de: {', '.join(DOCUMENTOS)}")
    data_emissao: str = Field(examples=["2027-01-15"], description="Data ISO da emissão")
    valor_base: float | str | None = Field(
        default=None, examples=[1000], description="Valor base opcional em reais"
    )
    redutor_percentual: float | str | None = Field(
        default=None, examples=[60], description="Redutor percentual informado, de 0 a 100"
    )
    cobra_no_caixa: bool = Field(
        default=False, description="Se o sistema soma o destaque ao preço ou à guia"
    )

    @field_validator("valor_base", "redutor_percentual", mode="before")
    @classmethod
    def _numero_sem_booleano(cls, valor: object) -> object:
        if isinstance(valor, bool):
            raise ValueError("número obrigatório")
        return valor


class WebhookEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")
    url: str = Field(examples=["https://exemplo.com.br/hooks/cbs"])
    eventos: list[str] = Field(
        examples=[["regra.atualizada"]], description=f"Valores entre: {', '.join(EVENTOS)}"
    )
    segredo: str = Field(description="Segredo de 16 a 200 caracteres, nunca devolvido")


def _erro(status: int, codigo: str, mensagem: str) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={"erro": {"codigo": codigo, "mensagem": mensagem}},
    )


def criar_app(config: Config | None = None) -> FastAPI:
    config = config or Config.do_ambiente()
    regra_dados = carregar_regra()
    frescor = carregar_frescor()
    cache = CacheTTL()
    webhooks = RegistroWebhooks()
    contagens: Counter[str] = Counter()

    app = FastAPI(
        title="destaque-sem-cobranca-api",
        description=DESCRICAO,
        version="1.0.0",
        docs_url="/docs",
        redoc_url=None,
    )
    historico: dict[str, deque[float]] = defaultdict(deque)

    @app.middleware("http")
    async def proteções(request: Request, call_next: Any) -> Any:
        início = time.monotonic()
        request_id = uuid.uuid4().hex
        cliente = request.client.host if request.client else "desconhecido"
        agora = time.monotonic()
        fila = historico[cliente]
        while fila and agora - fila[0] > 60:
            fila.popleft()
        if len(fila) >= config.limite_requisicoes_minuto:
            resposta = _erro(429, "limite_de_requisicoes", "Muitas requisições; tente em 1 minuto.")
            resposta.headers["Retry-After"] = "60"
            return resposta
        fila.append(agora)
        tamanho = request.headers.get("content-length")
        if tamanho and tamanho.isdigit() and int(tamanho) > config.tamanho_maximo_corpo_bytes:
            return _erro(413, "corpo_muito_grande", "Corpo acima do tamanho máximo aceito.")
        resposta = await call_next(request)
        resposta.headers["X-Request-Id"] = request_id
        resposta.headers["X-Content-Type-Options"] = "nosniff"
        resposta.headers["X-Frame-Options"] = "DENY"
        resposta.headers["Referrer-Policy"] = "no-referrer"
        if "cache-control" not in resposta.headers:
            resposta.headers["Cache-Control"] = "no-store"
        resposta.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        contagens[f"{request.method} {request.url.path} {resposta.status_code}"] += 1
        logger.info(
            "auditoria rota=%s método=%s status=%s duracao_ms=%.1f request_id=%s",
            request.url.path,
            request.method,
            resposta.status_code,
            (time.monotonic() - início) * 1000,
            request_id,
        )
        return resposta

    @app.exception_handler(ErroDeEntrada)
    async def tratar_erro_entrada(_request: Request, exc: ErroDeEntrada) -> JSONResponse:
        return _erro(422, "entrada_invalida", str(exc))

    @app.exception_handler(RequestValidationError)
    async def tratar_validacao(_request: Request, _exc: RequestValidationError) -> JSONResponse:
        return _erro(422, "entrada_invalida", "Parametros inválidos; confira a documentação.")

    @app.exception_handler(404)
    async def tratar_404(_request: Request, _exc: Exception) -> JSONResponse:
        return _erro(404, "nao_encontrado", "Rota não encontrada.")

    @app.exception_handler(405)
    async def tratar_405(_request: Request, _exc: Exception) -> JSONResponse:
        return _erro(405, "metodo_nao_permitido", "Método não permitido nesta rota.")

    def com_etag(request: Request, corpo: dict[str, Any]) -> JSONResponse:
        bruto = json.dumps(corpo, ensure_ascii=False, sort_keys=True).encode("utf-8")
        etag = '"' + hashlib.sha256(bruto).hexdigest()[:32] + '"'
        cabeçalhos = {"ETag": etag, "Cache-Control": "public, max-age=300"}
        if request.headers.get("if-none-match") == etag:
            return JSONResponse(status_code=304, content=None, headers=cabeçalhos)
        return JSONResponse(content=corpo, headers=cabeçalhos)

    @app.get("/health", tags=["operacao"])
    async def health() -> dict[str, Any]:
        return {"status": "ok", "servico": "destaque-sem-cobranca-api", "versao": "1.0.0"}

    @app.get("/v1/regra", tags=["regra"])
    async def regra(request: Request) -> JSONResponse:
        corpo = cache.obter_ou_calcular(
            "regra",
            lambda: {
                "regra": regra_dados["regra"],
                "metodologia_resumo": regra_dados["metodologia_resumo"],
                "versao_dados": VERSAO_DADOS,
                "frescor": frescor,
            },
        )
        return com_etag(request, corpo)

    @app.get("/v1/fontes", tags=["regra"])
    async def fontes(request: Request) -> JSONResponse:
        corpo = cache.obter_ou_calcular(
            "fontes", lambda: {"fontes": regra_dados["fontes"], "frescor": frescor}
        )
        return com_etag(request, corpo)

    @app.get("/v1/metodologia", tags=["regra"])
    async def metodologia() -> dict[str, Any]:
        return {
            "resumo": regra_dados["metodologia_resumo"],
            "modelo_declarado": [
                "Janeiro e fevereiro de 2027: destaque de CBS de 10,4% e IBS de "
                "0,1% como teste, sem recolhimento até 28/02/2027.",
                "Redutor percentual informado por quem chama, aplicado de forma "
                "proporcional à CBS e ao IBS destacados; a API não classifica "
                "operação, produto, serviço nem NCM.",
                "Exceção do Simples puro: sem destaque no recorte. Simples com "
                "opção pelo regime regular destaca como os demais.",
                "Fora do período, destaque e recolhimento são null com motivo: "
                "nenhuma prorrogação do teste é presumida para março em diante.",
                "Erro de caixa: se o sistema cobra o destaque, o erro por "
                "documento é o destaque total, porque o recolhimento é zero.",
                "Valores em centavos inteiros, arredondamento metade para cima, "
                "sem float binário no cálculo.",
            ],
            "limites": [
                "Não emite nota, não valida XML e não substitui orientação fiscal.",
                "Não cobre crédito, split payment, imposto seletivo nem a regra "
                "de março de 2027 em diante, fora do recorte publicado.",
                "Webhook local em memória: reiniciar o serviço apaga assinaturas; "
                "para produção, persista no seu sistema e use o polling de "
                "/v1/mudancas.",
            ],
            "frescor": frescor,
        }

    @app.get("/v1/mudancas", tags=["regra"])
    async def mudancas(
        request: Request,
        desde: str | None = Query(default=None, examples=["2026.12.28"]),
    ) -> JSONResponse:
        corpo = mudancas_desde(desde)
        corpo["frescor"] = frescor
        return com_etag(request, corpo)

    def _consultar(dados: dict[str, Any]) -> dict[str, Any]:
        resultado = consultar(entrada_de_dict(dados))
        resultado["frescor"] = frescor
        return resultado

    @app.post("/v1/destaque", tags=["consulta"])
    async def post_destaque(entrada: ConsultaEntrada) -> dict[str, Any]:
        return _consultar(entrada.model_dump(exclude_none=True))

    @app.get("/v1/destaque", tags=["consulta"])
    async def get_destaque(
        regime: str = Query(examples=["lucro_presumido"]),
        documento: str = Query(examples=["nfe_55"]),
        data_emissao: str = Query(examples=["2027-01-15"]),
        valor_base: str | None = Query(default=None, examples=["1000"]),
        redutor_percentual: str | None = Query(default=None, examples=["60"]),
        cobra_no_caixa: bool = Query(default=False),
    ) -> dict[str, Any]:
        dados: dict[str, Any] = {
            "regime": regime,
            "documento": documento,
            "data_emissao": data_emissao,
            "cobra_no_caixa": cobra_no_caixa,
        }
        if valor_base is not None:
            dados["valor_base"] = valor_base
        if redutor_percentual is not None:
            dados["redutor_percentual"] = redutor_percentual
        return _consultar(dados)

    @app.post("/v1/webhooks", tags=["webhook"], status_code=201)
    async def registrar_webhook(entrada: WebhookEntrada) -> dict[str, Any]:
        assinatura = webhooks.registrar(entrada.url, entrada.eventos, entrada.segredo)
        return {
            "assinatura": assinatura.publica(),
            "assinatura_cabecalho": (
                "X-Destaque-Assinatura: sha256=<hmac do corpo com o seu segredo>"
            ),
            "observacao": "Assinatura local em memória; o segredo não e devolvido.",
        }

    @app.get("/v1/webhooks", tags=["webhook"])
    async def listar_webhooks() -> dict[str, Any]:
        return {"assinaturas": webhooks.listar()}

    @app.post("/v1/webhooks/{assinatura_id}/disparar-teste", tags=["webhook"])
    async def disparar_teste(assinatura_id: str) -> JSONResponse:
        assinatura = webhooks.obter(assinatura_id)
        if assinatura is None:
            return _erro(404, "nao_encontrado", "Assinatura não encontrada.")
        evento = montar_evento("regra.teste")
        # Entrega é rede síncrona com retry limitado: fora do event loop.
        resultado = await run_in_threadpool(entregar, assinatura, evento)
        return JSONResponse(content={"evento": evento["tipo"], **resultado})

    @app.post("/v1/webhooks/{assinatura_id}/disparar-mudancas", tags=["webhook"])
    async def disparar_mudancas(
        assinatura_id: str, desde: str | None = Query(default=None)
    ) -> JSONResponse:
        assinatura = webhooks.obter(assinatura_id)
        if assinatura is None:
            return _erro(404, "nao_encontrado", "Assinatura não encontrada.")
        evento = montar_evento("regra.atualizada", desde)
        # Entrega é rede síncrona com retry limitado: fora do event loop.
        resultado = await run_in_threadpool(entregar, assinatura, evento)
        return JSONResponse(content={"evento": evento["tipo"], **resultado})

    @app.get("/v1/auditoria/resumo", tags=["operacao"])
    async def auditoria_resumo() -> dict[str, Any]:
        return {
            "contagens": dict(sorted(contagens.items())),
            "cache": cache.resumo(),
            "observacao": "Somente contagens por rota e status; sem IP, sem corpo, sem segredo.",
        }

    return app


app = criar_app()
