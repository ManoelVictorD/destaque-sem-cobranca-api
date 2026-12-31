"""Tabela de decisão ESP-14: regime x período do destaque sem cobrança.

Colunas: regime regular em jan/fev 2027 destaca sem recolher; Simples
puro é exceção; MEI sem regra publicada no recorte; fora do período,
null com motivo. Sem inventar alíquota.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from destaque_sem_cobranca_api.core.destaque import Entrada, consultar


def _entrada(regime: str, data: date) -> Entrada:
    return Entrada(
        regime=regime,
        documento="nfe_55",
        data_emissao=data,
        valor_base=Decimal("1000"),
        cobra_no_caixa=True,
    )


def test_regime_regular_no_periodo_destaca_sem_recolher() -> None:
    for regime in ("lucro_real", "lucro_presumido", "simples_regime_regular"):
        r = consultar(_entrada(regime, date(2027, 1, 15)))
        assert r["destaque_obrigatorio"] is True, regime
        assert r["recolhimento_devido_centavos"] == 0, regime
        assert r["erro_caixa_centavos"] == 10500, regime


def test_simples_puro_excecao_e_mei_sem_regra_no_recorte() -> None:
    simples = consultar(_entrada("simples_puro", date(2027, 1, 15)))
    assert simples["destaque_obrigatorio"] is False
    assert simples["aliquota_cbs_destaque_percentual"] is None
    mei = consultar(_entrada("mei", date(2027, 1, 15)))
    assert mei["destaque_obrigatorio"] is None
    assert mei["aliquota_cbs_destaque_percentual"] is None


def test_fora_do_periodo_null_com_motivo() -> None:
    for data in (date(2026, 12, 31), date(2027, 3, 1)):
        r = consultar(_entrada("lucro_presumido", data))
        assert r["fase"] == "fora_do_periodo"
        assert r["recolhimento_devido_centavos"] is None
        assert any("null" in aviso for aviso in r["avisos"])
