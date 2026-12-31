"""Núcleo: destaque sem recolhimento, redutor, exceção e fronteiras."""

from __future__ import annotations

import pytest

from destaque_sem_cobranca_api.core.destaque import (
    ErroDeEntrada,
    consultar,
    entrada_de_dict,
    formatar_reais,
    mudancas_desde,
    para_decimal,
)

BASE = {
    "regime": "lucro_presumido",
    "documento": "nfe_55",
    "data_emissao": "2027-01-15",
    "valor_base": 1000,
}


def consulta(**mudancas: object) -> dict:
    return consultar(entrada_de_dict({**BASE, **mudancas}))


def test_janeiro_2027_destaque_sem_recolhimento() -> None:
    resultado = consulta(cobra_no_caixa=True)
    assert resultado["fase"] == "teste_sem_recolhimento"
    assert resultado["destaque_obrigatorio"] is True
    assert resultado["aliquota_cbs_destaque_percentual"] == 10.4
    assert resultado["aliquota_ibs_destaque_percentual"] == 0.1
    assert resultado["valor_cbs_destaque_centavos"] == 10400
    assert resultado["valor_ibs_destaque_centavos"] == 100
    assert resultado["valor_destaque_total_centavos"] == 10500
    assert resultado["valor_destaque_total"] == "R$ 105,00"
    assert resultado["recolhimento_devido_centavos"] == 0
    assert resultado["recolhimento_devido"] == "R$ 0,00"
    assert resultado["erro_caixa_centavos"] == 10500
    assert resultado["vigencia"] == {"inicio": "2027-01-01", "fim": "2027-02-28"}
    assert resultado["versao_dados"] == "2026.12.28"
    assert "RFB/CGIBS" in resultado["fundamento"]


def test_sem_cobrar_no_caixa_erro_zero() -> None:
    resultado = consulta()
    assert resultado["cobra_no_caixa"] is False
    assert resultado["erro_caixa_centavos"] == 0
    assert resultado["erro_caixa"] == "R$ 0,00"


def test_fronteiras_do_periodo() -> None:
    assert consulta(data_emissao="2027-01-01")["fase"] == "teste_sem_recolhimento"
    assert consulta(data_emissao="2027-02-28")["fase"] == "teste_sem_recolhimento"
    for data in ("2026-12-31", "2027-03-01", "2028-01-15"):
        resultado = consulta(data_emissao=data, cobra_no_caixa=True)
        assert resultado["fase"] == "fora_do_periodo"
        assert resultado["destaque_obrigatorio"] is None
        assert resultado["aliquota_cbs_destaque_percentual"] is None
        assert resultado["recolhimento_devido_centavos"] is None
        assert resultado["erro_caixa_centavos"] is None


def test_redutor_proporcional() -> None:
    reduzida = consulta(redutor_percentual=60, cobra_no_caixa=True)
    assert reduzida["aliquota_cbs_destaque_percentual"] == 4.16
    assert reduzida["aliquota_ibs_destaque_percentual"] == 0.04
    assert reduzida["valor_destaque_total_centavos"] == 4200
    assert reduzida["erro_caixa_centavos"] == 4200
    assert consulta(redutor_percentual="30")["aliquota_cbs_destaque_percentual"] == 7.28
    zerada = consulta(redutor_percentual=100, cobra_no_caixa=True)
    assert zerada["valor_destaque_total_centavos"] == 0
    assert zerada["erro_caixa_centavos"] == 0
    assert consulta(redutor_percentual=0)["aliquota_cbs_destaque_percentual"] == 10.4


def test_simples_puro_excecao_e_regime_regular_destaca() -> None:
    simples = consulta(regime="simples_puro", cobra_no_caixa=True)
    assert simples["fase"] == "excecao_simples_puro"
    assert simples["destaque_obrigatorio"] is False
    assert simples["aliquota_cbs_destaque_percentual"] is None
    assert simples["recolhimento_devido_centavos"] is None
    assert simples["erro_caixa_centavos"] is None
    regular = consulta(regime="simples_regime_regular")
    assert regular["fase"] == "teste_sem_recolhimento"
    assert regular["aliquota_cbs_destaque_percentual"] == 10.4
    mei = consulta(regime="mei")
    assert mei["fase"] == "conferir_regime"
    assert mei["destaque_obrigatorio"] is None


def test_sem_valor_base_e_arredondamento() -> None:
    sem_valor = consultar(entrada_de_dict({k: v for k, v in BASE.items() if k != "valor_base"}))
    assert sem_valor["valor_base_centavos"] is None
    assert sem_valor["valor_destaque_total_centavos"] is None
    assert sem_valor["erro_caixa_centavos"] is None
    assert sem_valor["recolhimento_devido_centavos"] == 0
    arredondado = consulta(valor_base="333,33", cobra_no_caixa=True)
    assert arredondado["valor_cbs_destaque_centavos"] == 3467
    assert arredondado["valor_ibs_destaque_centavos"] == 33
    assert formatar_reais(123456) == "R$ 1.234,56"
    assert formatar_reais(-105) == "-R$ 1,05"
    assert formatar_reais(None) is None


@pytest.mark.parametrize(
    "mudancas",
    [
        {"regime": "x"},
        {"documento": "x"},
        {"data_emissao": "15/01/2027"},
        {"data_emissao": "2027-02-30"},
        {"data_emissao": "2019-01-01"},
        {"data_emissao": None},
        {"valor_base": 0},
        {"valor_base": -1},
        {"valor_base": True},
        {"valor_base": "1,234"},
        {"valor_base": []},
        {"redutor_percentual": -1},
        {"redutor_percentual": 101},
        {"redutor_percentual": "abc"},
        {"redutor_percentual": True},
        {"redutor_percentual": "1,23456"},
        {"cobra_no_caixa": "sim"},
        {"campo_extra": 1},
    ],
)
def test_entrada_invalida(mudancas: dict) -> None:  # type: ignore[type-arg]
    with pytest.raises(ErroDeEntrada):
        entrada_de_dict({**BASE, **mudancas})


def test_entrada_nao_objeto_e_decimal() -> None:
    with pytest.raises(ErroDeEntrada):
        entrada_de_dict("lixo")
    with pytest.raises(ErroDeEntrada):
        para_decimal(None, "valor_base")
    assert str(para_decimal("1.000,50", "valor_base")) == "1000.50"
    assert str(para_decimal(1000, "valor_base")) == "1000"


def test_mudancas_desde() -> None:
    todas = mudancas_desde(None)
    assert todas["versao_dados_atual"] == "2026.12.28"
    assert len(todas["mudancas"]) == 2
    recentes = mudancas_desde("2026.12.28")
    assert [m["versao_dados"] for m in recentes["mudancas"]] == ["2027.03.01"]
    with pytest.raises(ErroDeEntrada):
        mudancas_desde("ontem")
