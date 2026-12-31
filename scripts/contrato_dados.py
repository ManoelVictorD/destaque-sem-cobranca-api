"""Contrato de dados da regra do destaque sem recolhimento.

Cada expectativa reprova alto no CI, com relatório em
reports/contrato-dados.json. Cobre data/regra-destaque.json e
data/frescor.json: campos obrigatórios, tipos, CBS de destaque de
10,4%, IBS de 0,1%, recolhimento zero, período de janeiro e fevereiro
de 2027, fontes com data de fonte e de conferência e validade de
frescor entre 1 e 90 dias.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _data_iso(valor: object) -> bool:
    if not isinstance(valor, str):
        return False
    try:
        date.fromisoformat(valor)
    except ValueError:
        return False
    return True


def validar(raiz: Path = RAIZ) -> list[str]:
    """Devolve a lista de violações do contrato de dados (vazia = passa)."""
    problemas: list[str] = []
    regra = json.loads((raiz / "data" / "regra-destaque.json").read_text(encoding="utf-8"))
    frescor = json.loads((raiz / "data" / "frescor.json").read_text(encoding="utf-8"))

    for campo in ("atualizado_em", "fontes", "regra", "versao_dados"):
        if campo not in regra:
            problemas.append(f"regra-destaque.json sem campo obrigatório: {campo}")
    if not _data_iso(regra.get("atualizado_em")):
        problemas.append("regra-destaque.json: atualizado_em não é data ISO")

    fontes = regra.get("fontes")
    if not isinstance(fontes, list) or not 1 <= len(fontes) <= 20:
        problemas.append("regra-destaque.json: fontes fora do volume esperado (1 a 20)")
        fontes = []
    for fonte in fontes:
        if not isinstance(fonte, dict):
            problemas.append("regra-destaque.json: fonte que não é objeto")
            continue
        for campo in ("id", "nome", "fonte", "data_fonte", "data_conferencia"):
            if not fonte.get(campo):
                problemas.append(f"fonte {fonte.get('id', '?')} sem {campo}")
        for campo in ("data_fonte", "data_conferencia"):
            if fonte.get(campo) and not _data_iso(fonte[campo]):
                problemas.append(f"fonte {fonte.get('id', '?')}: {campo} não é data ISO")

    bloco = regra.get("regra", {})
    if bloco.get("cbs_destaque_percentual") != 10.4:
        problemas.append("CBS de destaque deveria ser 10,4% no recorte")
    if bloco.get("ibs_destaque_percentual") != 0.1:
        problemas.append("IBS de destaque deveria ser 0,1% no recorte")
    if bloco.get("recolhimento_devido_centavos") != 0:
        problemas.append("recolhimento do período deveria ser zero")
    if bloco.get("periodo_inicio") != "2027-01-01" or bloco.get("periodo_fim") != "2027-02-28":
        problemas.append("período deveria ser janeiro e fevereiro de 2027")

    if not _data_iso(frescor.get("atualizado_em")):
        problemas.append("frescor.json: atualizado_em não é data ISO")
    validade = frescor.get("validade_dias")
    if not isinstance(validade, int) or not 1 <= validade <= 90:
        problemas.append(f"frescor.json: validade_dias fora de 1 a 90: {validade!r}")
    if not frescor.get("fonte"):
        problemas.append("frescor.json sem fonte declarada")
    return problemas


def main() -> int:
    problemas = validar()
    destino = RAIZ / "reports"
    destino.mkdir(parents=True, exist_ok=True)
    relatório = {"contrato_de_dados": "destaque-sem-cobranca-api", "violações": problemas}
    (destino / "contrato-dados.json").write_text(
        json.dumps(relatório, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if problemas:
        print("CONTRATO DE DADOS REPROVADO:")
        for problema in problemas:
            print(" -", problema)
        return 1
    print("contrato de dados OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
