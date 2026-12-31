"use strict";
/* Núcleo espelhado da API: mesma regra, mesmo resultado, contrato testado.
   Janeiro e fevereiro de 2027 destacam CBS de 10,4% e IBS de 0,1% como
   teste, sem recolhimento até 28/02/2027, com redutor informado e
   exceção do Simples puro (RFB/CGIBS, 24 a 28/12/2026). Fora do período,
   null com motivo, nunca número inventado. */

const AVISO_FISCAL = "Resposta de apoio a integração, com recorte declarado e fonte citada. " +
  "Não substitui orientação fiscal nem a conferência da norma vigente na emissão.";
const FUNDAMENTO = "RFB/CGIBS, 24 a 28/12/2026: em janeiro e fevereiro de 2027 o documento " +
  "fiscal destaca CBS de 10,4% e IBS de 0,1% como teste, sem recolhimento até 28/02/2027, " +
  "com redutores e exceção do Simples puro.";

function arredondar(valor) {
  return Math.round((valor + Number.EPSILON) * 10000) / 10000;
}

function consultar(entrada) {
  const data = entrada.dataEmissao;
  const noPeriodo = data >= "2027-01-01" && data <= "2027-02-28";
  const avisos = [];
  let fase, cbs = null, ibs = null, destaqueObrigatorio = null, recolhimento = null;
  if (!noPeriodo) {
    fase = "fora_do_periodo";
    avisos.push("Fora de janeiro e fevereiro de 2027 esta versão dos dados não publica " +
      "a regra: destaque e recolhimento devolvidos como null, nunca como zero presumido " +
      "nem como prorrogação inventada do teste.");
  } else if (entrada.regime === "simples_puro") {
    fase = "excecao_simples_puro";
    destaqueObrigatorio = false;
    avisos.push("Exceção do Simples puro no recorte declarado: sem destaque de CBS e IBS " +
      "no documento. Quem optou pelo regime regular usa simples_regime_regular e destaca " +
      "como os demais.");
  } else if (entrada.regime === "mei") {
    fase = "conferir_regime";
    avisos.push("A fonte do recorte nomeia a exceção do Simples puro e não publica a regra " +
      "do MEI neste período: null com motivo, confirme com a contabilidade antes de " +
      "destacar ou deixar de destacar.");
  } else {
    fase = "teste_sem_recolhimento";
    destaqueObrigatorio = true;
    const fator = 1 - entrada.redutorPercentual / 100;
    cbs = arredondar(10.4 * fator);
    ibs = arredondar(0.1 * fator);
    recolhimento = 0;
    avisos.push("Destaque de teste no documento, sem recolhimento até 28/02/2027: o valor " +
      "destacado informa, não cobra. Sistema que soma o destaque ao preço ou à guia erra " +
      "o caixa do cliente e o seu.");
    if (entrada.redutorPercentual > 0) {
      avisos.push("Redutor informado por quem chama aplicado de forma proporcional à CBS e " +
        "ao IBS destacados; a API não classifica a operação nem confere se o redutor cabe " +
        "no caso.");
    }
  }
  const baseCentavos = entrada.valorBaseCentavos != null ? entrada.valorBaseCentavos : null;
  const valorCbs = baseCentavos != null && cbs != null
    ? Math.round(baseCentavos * cbs / 100) : null;
  const valorIbs = baseCentavos != null && ibs != null
    ? Math.round(baseCentavos * ibs / 100) : null;
  const destaqueTotal = valorCbs != null && valorIbs != null ? valorCbs + valorIbs : null;
  const erroCaixa = fase === "teste_sem_recolhimento" && destaqueTotal != null
    ? (entrada.cobraNoCaixa ? destaqueTotal : 0) : null;
  if (entrada.cobraNoCaixa && fase === "teste_sem_recolhimento") {
    avisos.push("Seu sistema cobra o destaque no caixa: o erro por documento é o destaque " +
      "total calculado, porque o recolhimento do período é zero.");
  }
  avisos.push(AVISO_FISCAL);
  return {
    regime: entrada.regime, documento: entrada.documento, data_emissao: data, fase,
    destaque_obrigatorio: destaqueObrigatorio,
    aliquota_cbs_destaque_percentual: cbs,
    aliquota_ibs_destaque_percentual: ibs,
    redutor_percentual: entrada.redutorPercentual,
    valor_base_centavos: baseCentavos,
    valor_cbs_destaque_centavos: valorCbs,
    valor_ibs_destaque_centavos: valorIbs,
    valor_destaque_total_centavos: destaqueTotal,
    recolhimento_devido_centavos: recolhimento,
    cobra_no_caixa: entrada.cobraNoCaixa,
    erro_caixa_centavos: erroCaixa,
    vigencia: { inicio: "2027-01-01", fim: "2027-02-28" },
    fundamento: FUNDAMENTO,
    fontes: ["rfb-cgibs-2026-12"],
    avisos, versao_dados: "2026.12.28",
  };
}

function paraCentavos(texto, campo) {
  const limpo = String(texto).trim().replace(/\./g, "").replace(",", ".");
  if (!/^\d+(\.\d{1,2})?$/.test(limpo)) {
    throw new Error(campo + ": informe um valor em reais, por exemplo 1000 ou 1000,50.");
  }
  const centavos = Math.round(Number(limpo) * 100);
  if (centavos <= 0 || centavos > 99999999999) {
    throw new Error(campo + ": valor fora do intervalo suportado, de R$ 0,01 a R$ 999.999.999,99; confira se não sobrou um zero a mais.");
  }
  return centavos;
}

function formatarReais(centavos) {
  if (centavos == null) return "";
  const inteiro = String(Math.floor(centavos / 100)).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  return "R$ " + inteiro + "," + String(centavos % 100).padStart(2, "0");
}

function formatarPercentual(valor) {
  if (valor == null) return "não publicado no recorte";
  return valor.toFixed(4).replace(/0+$/, "").replace(/\.$/, ",0").replace(".", ",") + "%";
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { consultar, paraCentavos, formatarReais, formatarPercentual };
}

/* Interface: só no navegador. Texto sempre por textContent. */
if (typeof document !== "undefined") {
  const $ = (id) => document.getElementById(id);
  const FASES = {
    teste_sem_recolhimento: "Destaque de teste: informa na nota, não recolhe no período.",
    excecao_simples_puro: "Exceção do Simples puro: sem destaque no recorte.",
    conferir_regime: "Regime sem regra publicada no recorte: confirme antes de destacar.",
    fora_do_periodo: "Fora do período declarado: sem regra inventada.",
  };
  const CARIMBOS = {
    teste_sem_recolhimento: "teste sem recolhimento",
    excecao_simples_puro: "exceção simples puro",
    conferir_regime: "conferir regime",
    fora_do_periodo: "fora do período",
  };

  function lerEntrada() {
    const data = $("data-emissao").value;
    if (!/^\d{4}-\d{2}-\d{2}$/.test(data)) throw new Error("Data de emissão: informe a data no formato dia, mês e ano, por exemplo 15/01/2027.");
    const bruto = $("valor-base").value.trim();
    const redutorBruto = $("redutor").value.trim().replace(",", ".");
    const redutor = redutorBruto === "" ? 0 : Number(redutorBruto);
    if (!Number.isFinite(redutor) || redutor < 0 || redutor > 100) {
      throw new Error("Redutor: informe um percentual de 0 a 100, por exemplo 60.");
    }
    return {
      regime: $("regime").value, documento: $("documento").value,
      dataEmissao: data, redutorPercentual: redutor,
      cobraNoCaixa: $("cobra-caixa").checked,
      valorBaseCentavos: bruto === "" ? null : paraCentavos(bruto, "Valor base"),
    };
  }

  function atualizar() {
    const erro = $("erro");
    const carregando = $("carregando");
    if (carregando) carregando.hidden = true;
    document.querySelector(".resultado").setAttribute("aria-busy", "false");
    try {
      const resultado = consultar(lerEntrada());
      erro.hidden = true;
      $("fase").textContent = FASES[resultado.fase];
      $("carimbo").textContent = CARIMBOS[resultado.fase];
      $("cbs").textContent = formatarPercentual(resultado.aliquota_cbs_destaque_percentual);
      $("ibs").textContent = formatarPercentual(resultado.aliquota_ibs_destaque_percentual);
      $("destaque-total").textContent = resultado.valor_destaque_total_centavos != null
        ? formatarReais(resultado.valor_destaque_total_centavos) : "sem valor base";
      $("recolhimento").textContent = resultado.recolhimento_devido_centavos != null
        ? formatarReais(resultado.recolhimento_devido_centavos) : "não publicado no recorte";
      $("erro-caixa").textContent = resultado.erro_caixa_centavos != null
        ? formatarReais(resultado.erro_caixa_centavos) : "não calculado no recorte";
      $("valor-cbs").textContent = resultado.valor_cbs_destaque_centavos != null
        ? " = " + formatarReais(resultado.valor_cbs_destaque_centavos) : "";
      $("valor-ibs").textContent = resultado.valor_ibs_destaque_centavos != null
        ? " = " + formatarReais(resultado.valor_ibs_destaque_centavos) : "";
      $("destaque").textContent = resultado.destaque_obrigatorio == null
        ? "regra não publicada no recorte"
        : resultado.destaque_obrigatorio ? "sim, destaque de teste" : "não, exceção do recorte";
      $("vigencia").textContent = resultado.vigencia.inicio + " a " + resultado.vigencia.fim;
      $("destaque-obs").textContent = resultado.fase === "teste_sem_recolhimento"
        ? "O destaque aparece no documento como teste e o recolhimento do período é zero. Não some o destaque ao preço nem à guia."
        : "Confira os avisos abaixo: fora do recorte, a resposta é null com o motivo.";
      $("fundamento").textContent = "Fundamento: " + resultado.fundamento;
      const lista = $("avisos");
      lista.replaceChildren(...resultado.avisos.map((texto) => {
        const item = document.createElement("li");
        item.textContent = texto;
        return item;
      }));
      $("json-resposta").textContent = JSON.stringify(resultado, null, 2);
    } catch (falha) {
      erro.textContent = falha.message;
      erro.hidden = false;
    }
  }

  const EXEMPLOS = {
    janeiro: { regime: "lucro_presumido", documento: "nfe_55", data: "2027-01-15",
               valor: "1000", redutor: "0", cobra: true },
    fevereiro: { regime: "lucro_real", documento: "nfce_65", data: "2027-02-28",
                 valor: "250", redutor: "0", cobra: false },
    reduzida: { regime: "lucro_presumido", documento: "nfce_65", data: "2027-02-10",
                valor: "250", redutor: "60", cobra: true },
    simples: { regime: "simples_puro", documento: "nfce_65", data: "2027-01-15",
               valor: "1000", redutor: "0", cobra: false },
  };
  function aplicarExemplo(nome) {
    const exemplo = EXEMPLOS[nome];
    $("regime").value = exemplo.regime;
    $("documento").value = exemplo.documento;
    $("data-emissao").value = exemplo.data;
    $("valor-base").value = exemplo.valor;
    $("redutor").value = exemplo.redutor;
    $("cobra-caixa").checked = exemplo.cobra;
    atualizar();
  }

  document.querySelectorAll("[data-exemplo]").forEach((botao) => {
    botao.addEventListener("click", () => aplicarExemplo(botao.dataset.exemplo));
  });
  $("formulario").addEventListener("input", atualizar);
  $("formulario").addEventListener("submit", (evento) => evento.preventDefault());
  aplicarExemplo("janeiro");
}
