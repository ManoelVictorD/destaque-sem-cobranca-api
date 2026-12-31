"""Carregamento e validação dos dados da regra e do frescor.

Dado sem fonte, sem data de conferência ou com alíquota divergente do
núcleo reprova na carga: a API não sobe com dado que não dá para auditar.
"""

from __future__ import annotations

import json
import os
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

from .destaque import (
    CBS_DESTAQUE_PERCENTUAL,
    IBS_DESTAQUE_PERCENTUAL,
    PERIODO_FIM,
    PERIODO_INICIO,
)


def diretorio_dados() -> Path:
    configurado = os.environ.get("DESTAQUE_SEM_COBRANCA_DADOS")
    if configurado:
        return Path(configurado)
    return Path(__file__).resolve().parents[3] / "data"


def _ler_json(nome: str) -> dict[str, Any]:
    caminho = diretorio_dados() / nome
    with caminho.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    if not isinstance(dados, dict):
        raise ValueError(f"{nome}: objeto JSON obrigatório")
    return dados


def carregar_regra() -> dict[str, Any]:
    dados = _ler_json("regra-destaque.json")
    regra = dados.get("regra")
    if not isinstance(regra, dict):
        raise ValueError("regra-destaque.json: bloco regra obrigatório")
    if Decimal(str(regra.get("cbs_destaque_percentual"))) != CBS_DESTAQUE_PERCENTUAL:
        raise ValueError("regra-destaque.json: CBS de destaque diverge do núcleo")
    if Decimal(str(regra.get("ibs_destaque_percentual"))) != IBS_DESTAQUE_PERCENTUAL:
        raise ValueError("regra-destaque.json: IBS de destaque diverge do núcleo")
    if regra.get("periodo_inicio") != PERIODO_INICIO.isoformat():
        raise ValueError("regra-destaque.json: início do período diverge do núcleo")
    if regra.get("periodo_fim") != PERIODO_FIM.isoformat():
        raise ValueError("regra-destaque.json: fim do período diverge do núcleo")
    if regra.get("recolhimento_devido_centavos") != 0:
        raise ValueError("regra-destaque.json: recolhimento do período deve ser zero")
    fontes = dados.get("fontes")
    if not isinstance(fontes, list) or not fontes:
        raise ValueError("regra-destaque.json: fontes obrigatórias")
    for fonte in fontes:
        for campo in ("id", "nome", "assunto", "fonte", "data_fonte", "data_conferencia"):
            if not fonte.get(campo):
                raise ValueError(f"regra-destaque.json: fonte sem {campo}")
        date.fromisoformat(str(fonte["data_fonte"]))
        date.fromisoformat(str(fonte["data_conferencia"]))
    return dados


def carregar_frescor() -> dict[str, Any]:
    dados = _ler_json("frescor.json")
    atualizado = date.fromisoformat(str(dados["atualizado_em"]))
    validade = int(dados["validade_dias"])
    if validade <= 0:
        raise ValueError("frescor.json: validade_dias positiva obrigatória")
    dados["valido_ate"] = (atualizado + timedelta(days=validade)).isoformat()
    return dados


def frescor_vencido(hoje: date | None = None) -> bool:
    frescor = carregar_frescor()
    return (hoje or date.today()) > date.fromisoformat(str(frescor["valido_ate"]))
