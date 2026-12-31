"""Linha de comando: mesmo núcleo da API e da demo, saida JSON."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .config import Config
from .core.destaque import ErroDeEntrada, consultar, entrada_de_dict, mudancas_desde
from .core.dados import carregar_frescor, carregar_regra


def _imprimir(dados: Any) -> None:
    print(json.dumps(dados, ensure_ascii=False, indent=2))


def _ler_entrada(caminho: str | None) -> dict[str, Any]:
    texto = sys.stdin.read() if caminho in (None, "-") else open(caminho, encoding="utf-8").read()
    try:
        dados = json.loads(texto)
    except json.JSONDecodeError:
        raise ErroDeEntrada("entrada: JSON inválido") from None
    if not isinstance(dados, dict):
        raise ErroDeEntrada("entrada: objeto JSON obrigatório")
    return dados


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="destaque-sem-cobranca-api",
        description=(
            "Destaque de CBS e IBS sem recolhimento em janeiro e fevereiro de "
            "2027, com redutor, exceção do Simples puro e erro de caixa. "
            "Não substitui orientação fiscal."
        ),
    )
    sub = parser.add_subparsers(dest="comando", required=True)

    p_consultar = sub.add_parser("consultar", help="consulta destaque sem recolhimento")
    p_consultar.add_argument("--entrada", help="arquivo JSON; sem ele, le da entrada padrão")
    p_consultar.add_argument("--regime")
    p_consultar.add_argument("--documento")
    p_consultar.add_argument("--redutor-percentual")
    p_consultar.add_argument("--cobra-no-caixa", action="store_true")
    p_consultar.add_argument("--data-emissao")
    p_consultar.add_argument("--valor-base")

    p_mudancas = sub.add_parser("mudancas", help="lista mudanças de regra desde a versão")
    p_mudancas.add_argument("--desde", help="versão AAAA.MM.DD, por exemplo 2026.12.28")

    sub.add_parser("regra", help="mostra a regra com fonte e frescor")
    sub.add_parser("fontes", help="lista as fontes com data de conferência")
    sub.add_parser("servir", help="sobe a API HTTP (uvicorn)")

    args = parser.parse_args(argv)
    try:
        if args.comando == "consultar":
            if args.regime:
                dados: dict[str, Any] = {
                    "regime": args.regime,
                    "documento": args.documento,
                    "data_emissao": args.data_emissao,
                    "cobra_no_caixa": args.cobra_no_caixa,
                }
                if args.valor_base:
                    dados["valor_base"] = args.valor_base
                if args.redutor_percentual:
                    dados["redutor_percentual"] = args.redutor_percentual
                dados = {chave: valor for chave, valor in dados.items() if valor is not None}
            else:
                dados = _ler_entrada(args.entrada)
            resultado = consultar(entrada_de_dict(dados))
            resultado["frescor"] = carregar_frescor()
            _imprimir(resultado)
        elif args.comando == "mudancas":
            _imprimir(mudancas_desde(args.desde))
        elif args.comando == "regra":
            dados_regra = carregar_regra()
            _imprimir(
                {
                    "regra": dados_regra["regra"],
                    "fontes": dados_regra["fontes"],
                    "frescor": carregar_frescor(),
                }
            )
        elif args.comando == "fontes":
            _imprimir({"fontes": carregar_regra()["fontes"], "frescor": carregar_frescor()})
        elif args.comando == "servir":
            import uvicorn

            config = Config.do_ambiente()
            uvicorn.run("destaque_sem_cobranca_api.app:app", host=config.host, port=config.porta)
    except ErroDeEntrada as exc:
        print(
            json.dumps({"erro": {"codigo": "entrada_invalida", "mensagem": str(exc)}}),
            file=sys.stderr,
        )
        return 2
    except ValueError as exc:
        print(
            json.dumps({"erro": {"codigo": "entrada_invalida", "mensagem": str(exc)}}),
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
