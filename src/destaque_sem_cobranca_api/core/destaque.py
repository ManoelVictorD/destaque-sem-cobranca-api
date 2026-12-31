"""Núcleo do destaque sem cobrança de janeiro e fevereiro de 2027.

Recorte declarado: documento fiscal emitido de 01/01/2027 a 28/02/2027
destaca CBS de 10,4% e IBS de 0,1% como teste, sem recolhimento no
período, com redutor informado por quem chama e exceção do Simples
puro (RFB/CGIBS, 24 a 28/12/2026). Fora do período, a resposta devolve
null com o motivo: esta API não extrapola a regra para março em diante
nem classifica operação, produto ou serviço. Não substitui orientação
fiscal.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

VERSAO_DADOS = "2026.12.28"
CBS_DESTAQUE_PERCENTUAL = Decimal("10.4")
IBS_DESTAQUE_PERCENTUAL = Decimal("0.1")
PERIODO_INICIO = date(2027, 1, 1)
PERIODO_FIM = date(2027, 2, 28)

REGIMES = (
    "lucro_real",
    "lucro_presumido",
    "simples_puro",
    "simples_regime_regular",
    "mei",
)
REGIMES_COM_DESTAQUE = ("lucro_real", "lucro_presumido", "simples_regime_regular")
DOCUMENTOS = ("nfe_55", "nfce_65", "nfse", "cte_57", "mdfe_58", "outro_dfe")
CAMPOS_ACEITOS = {
    "regime",
    "documento",
    "data_emissao",
    "valor_base",
    "redutor_percentual",
    "cobra_no_caixa",
}
VALOR_BASE_MAXIMO = Decimal("999999999.99")
AVISO_FISCAL = (
    "Resposta de apoio a integração, com recorte declarado e fonte citada. "
    "Não substitui orientação fiscal nem a conferência da norma vigente na emissão."
)
FUNDAMENTO = (
    "RFB/CGIBS, 24 a 28/12/2026: em janeiro e fevereiro de 2027 o documento "
    "fiscal destaca CBS de 10,4% e IBS de 0,1% como teste, sem recolhimento "
    "até 28/02/2027, com redutores e exceção do Simples puro."
)


class ErroDeEntrada(ValueError):
    """Entrada fora do contrato; a mensagem nunca ecoa o valor recebido."""


@dataclass(frozen=True)
class Entrada:
    regime: str
    documento: str
    data_emissao: date
    valor_base: Decimal | None = None
    redutor_percentual: Decimal = Decimal("0")
    cobra_no_caixa: bool = False


def _texto_opcao(dados: dict[str, Any], campo: str, opcoes: tuple[str, ...]) -> str:
    valor = dados.get(campo)
    if not isinstance(valor, str) or valor not in opcoes:
        raise ErroDeEntrada(f"{campo}: valor obrigatório entre {', '.join(opcoes)}")
    return valor


def _data_emissao(dados: dict[str, Any]) -> date:
    valor = dados.get("data_emissao")
    if not isinstance(valor, str):
        raise ErroDeEntrada("data_emissao: data ISO obrigatória, por exemplo 2027-01-15")
    try:
        data = date.fromisoformat(valor.strip())
    except ValueError:
        raise ErroDeEntrada("data_emissao: data ISO obrigatória, por exemplo 2027-01-15") from None
    if not date(2020, 1, 1) <= data <= date(2035, 12, 31):
        raise ErroDeEntrada("data_emissao: fora do intervalo suportado de 2020 a 2035")
    return data


def para_decimal(valor: object, campo: str) -> Decimal:
    """Converte valor monetário sem passar por float binário no cálculo."""
    if isinstance(valor, bool) or valor is None or isinstance(valor, (list, dict)):
        raise ErroDeEntrada(f"{campo}: número obrigatório, por exemplo 1000 ou 1000,50")
    texto = (
        str(valor).strip().replace(".", "").replace(",", ".") if isinstance(valor, str) else None
    )
    try:
        numero = Decimal(texto) if texto is not None else Decimal(str(valor))
    except Exception:
        raise ErroDeEntrada(f"{campo}: número obrigatório, por exemplo 1000 ou 1000,50") from None
    if not numero.is_finite() or numero <= 0 or numero > VALOR_BASE_MAXIMO:
        raise ErroDeEntrada(f"{campo}: valor positivo até {VALOR_BASE_MAXIMO} obrigatório")
    expoente = numero.as_tuple().exponent
    if isinstance(expoente, int) and -expoente > 2:
        raise ErroDeEntrada(f"{campo}: no máximo duas casas decimais")
    return numero


def _redutor(dados: dict[str, Any]) -> Decimal:
    valor = dados.get("redutor_percentual")
    if valor is None:
        return Decimal("0")
    if isinstance(valor, bool) or isinstance(valor, (list, dict)):
        raise ErroDeEntrada("redutor_percentual: número de 0 a 100, por exemplo 60")
    texto = str(valor).strip().replace(",", ".") if isinstance(valor, str) else None
    try:
        numero = Decimal(texto) if texto is not None else Decimal(str(valor))
    except Exception:
        raise ErroDeEntrada("redutor_percentual: número de 0 a 100, por exemplo 60") from None
    if not numero.is_finite() or numero < 0 or numero > 100:
        raise ErroDeEntrada("redutor_percentual: número de 0 a 100, por exemplo 60")
    expoente = numero.as_tuple().exponent
    if isinstance(expoente, int) and -expoente > 4:
        raise ErroDeEntrada("redutor_percentual: no máximo quatro casas decimais")
    return numero


def entrada_de_dict(dados: object) -> Entrada:
    if not isinstance(dados, dict):
        raise ErroDeEntrada("corpo: objeto JSON obrigatório")
    desconhecidos = sorted(set(dados) - CAMPOS_ACEITOS)
    if desconhecidos:
        raise ErroDeEntrada(f"campos não aceitos: {', '.join(desconhecidos)}")
    cobra = dados.get("cobra_no_caixa", False)
    if not isinstance(cobra, bool):
        raise ErroDeEntrada("cobra_no_caixa: verdadeiro ou falso")
    valor_base = dados.get("valor_base")
    return Entrada(
        regime=_texto_opcao(dados, "regime", REGIMES),
        documento=_texto_opcao(dados, "documento", DOCUMENTOS),
        data_emissao=_data_emissao(dados),
        valor_base=para_decimal(valor_base, "valor_base") if valor_base is not None else None,
        redutor_percentual=_redutor(dados),
        cobra_no_caixa=cobra,
    )


def _percentual(valor: Decimal | None) -> float | None:
    return float(valor) if valor is not None else None


def _valor_centavos(base: Decimal | None, aliquota: Decimal | None) -> int | None:
    if base is None or aliquota is None:
        return None
    return int((base * aliquota).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def formatar_reais(centavos: int | None) -> str | None:
    if centavos is None:
        return None
    sinal = "-" if centavos < 0 else ""
    absoluto = abs(centavos)
    inteiro = f"{absoluto // 100:,}".replace(",", ".")
    return f"{sinal}R$ {inteiro},{absoluto % 100:02d}"


def consultar(entrada: Entrada) -> dict[str, Any]:
    """Responde destaque, recolhimento, erro de caixa e fonte do recorte."""
    data = entrada.data_emissao
    no_periodo = PERIODO_INICIO <= data <= PERIODO_FIM
    avisos: list[str] = []
    cbs: Decimal | None = None
    ibs: Decimal | None = None
    destaque_obrigatorio: bool | None
    recolhimento: int | None = None

    if not no_periodo:
        fase = "fora_do_periodo"
        destaque_obrigatorio = None
        avisos.append(
            "Fora de janeiro e fevereiro de 2027 esta versão dos dados não publica "
            "a regra: destaque e recolhimento devolvidos como null, nunca como "
            "zero presumido nem como prorrogação inventada do teste."
        )
    elif entrada.regime == "simples_puro":
        fase = "excecao_simples_puro"
        destaque_obrigatorio = False
        avisos.append(
            "Exceção do Simples puro no recorte declarado: sem destaque de CBS e "
            "IBS no documento. Quem optou pelo regime regular usa "
            "simples_regime_regular e destaca como os demais."
        )
    elif entrada.regime == "mei":
        fase = "conferir_regime"
        destaque_obrigatorio = None
        avisos.append(
            "A fonte do recorte nomeia a exceção do Simples puro e não publica a "
            "regra do MEI neste período: null com motivo, confirme com a "
            "contabilidade antes de destacar ou deixar de destacar."
        )
    else:
        fase = "teste_sem_recolhimento"
        destaque_obrigatorio = True
        fator = Decimal("1") - entrada.redutor_percentual / Decimal("100")
        cbs = CBS_DESTAQUE_PERCENTUAL * fator
        ibs = IBS_DESTAQUE_PERCENTUAL * fator
        recolhimento = 0
        avisos.append(
            "Destaque de teste no documento, sem recolhimento até 28/02/2027: "
            "o valor destacado informa, não cobra. Sistema que soma o destaque "
            "ao preço ou à guia erra o caixa do cliente e o seu."
        )
        if entrada.redutor_percentual > 0:
            avisos.append(
                "Redutor informado por quem chama aplicado de forma proporcional "
                "à CBS e ao IBS destacados; a API não classifica a operação nem "
                "confere se o redutor cabe no caso."
            )

    valor_cbs = _valor_centavos(entrada.valor_base, cbs)
    valor_ibs = _valor_centavos(entrada.valor_base, ibs)
    destaque_total = (
        valor_cbs + valor_ibs if valor_cbs is not None and valor_ibs is not None else None
    )
    if fase == "teste_sem_recolhimento" and destaque_total is not None:
        erro_caixa: int | None = destaque_total if entrada.cobra_no_caixa else 0
    else:
        erro_caixa = None
    if entrada.cobra_no_caixa and fase == "teste_sem_recolhimento":
        avisos.append(
            "Seu sistema cobra o destaque no caixa: o erro por documento é o "
            "destaque total calculado, porque o recolhimento do período é zero."
        )

    return {
        "regime": entrada.regime,
        "documento": entrada.documento,
        "data_emissao": data.isoformat(),
        "fase": fase,
        "destaque_obrigatorio": destaque_obrigatorio,
        "aliquota_cbs_destaque_percentual": _percentual(cbs),
        "aliquota_ibs_destaque_percentual": _percentual(ibs),
        "redutor_percentual": _percentual(entrada.redutor_percentual),
        "valor_base_centavos": (
            int(entrada.valor_base * 100) if entrada.valor_base is not None else None
        ),
        "valor_cbs_destaque_centavos": valor_cbs,
        "valor_ibs_destaque_centavos": valor_ibs,
        "valor_destaque_total_centavos": destaque_total,
        "valor_cbs_destaque": formatar_reais(valor_cbs),
        "valor_ibs_destaque": formatar_reais(valor_ibs),
        "valor_destaque_total": formatar_reais(destaque_total),
        "recolhimento_devido_centavos": recolhimento,
        "recolhimento_devido": formatar_reais(recolhimento),
        "cobra_no_caixa": entrada.cobra_no_caixa,
        "erro_caixa_centavos": erro_caixa,
        "erro_caixa": formatar_reais(erro_caixa),
        "vigencia": {"inicio": PERIODO_INICIO.isoformat(), "fim": PERIODO_FIM.isoformat()},
        "fundamento": FUNDAMENTO,
        "fontes": ["rfb-cgibs-2026-12"],
        "avisos": [*avisos, AVISO_FISCAL],
        "recorte": (
            "Janeiro e fevereiro de 2027, destaque de teste sem recolhimento, "
            "redutor informado por quem chama e exceção do Simples puro. A API "
            "não classifica operação, produto, serviço nem NCM."
        ),
        "versao_dados": VERSAO_DADOS,
    }


MUDANCAS: tuple[dict[str, str], ...] = (
    {
        "versao_dados": "2026.12.28",
        "data": "2026-12-28",
        "tipo": "destaque_sem_recolhimento",
        "resumo": (
            "Janeiro e fevereiro de 2027: destaque de CBS de 10,4% e IBS de "
            "0,1% como teste, sem recolhimento até 28/02/2027, com redutores "
            "e exceção do Simples puro."
        ),
        "fonte": "RFB/CGIBS, 24 a 28/12/2026",
    },
    {
        "versao_dados": "2027.03.01",
        "data": "2027-03-01",
        "tipo": "fim_do_recorte",
        "resumo": (
            "Fim do período declarado: a partir de março de 2027 esta versão "
            "dos dados não publica a regra e devolve null com motivo até a "
            "fonte ser reconferida."
        ),
        "fonte": "Recorte declarado em 31/12/2026 a partir de RFB/CGIBS, 24 a 28/12/2026",
    },
)


def mudancas_desde(versao: str | None) -> dict[str, Any]:
    """Lista mudanças posteriores a versão informada, para polling e webhook."""
    if versao is not None and not re.fullmatch(r"\d{4}\.\d{2}\.\d{2}", versao):
        raise ErroDeEntrada("desde: versão no formato AAAA.MM.DD, por exemplo 2026.12.28")
    itens = [item for item in MUDANCAS if versao is None or item["versao_dados"] > versao]
    return {"desde": versao, "versao_dados_atual": VERSAO_DADOS, "mudancas": itens}
