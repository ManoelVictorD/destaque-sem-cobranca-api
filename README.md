# destaque-sem-cobranca-api

Destaca na nota, não cobra no caixa. Em janeiro e fevereiro de 2027 o
documento fiscal destaca CBS de 10,4% e IBS de 0,1% como teste, sem
recolhimento até 28/02/2027, com redutores e exceção do Simples puro
(RFB/CGIBS, 24 a 28/12/2026). Sistema que soma o destaque ao preço ou
à guia erra o caixa em cada documento. Esta API calcula o destaque, o
recolhimento devido e o erro de caixa, com fonte e recorte declarados.

Demonstração: https://manoelvictord.github.io/destaque-sem-cobranca-api/

## O que ela responde

Entrada: regime, documento, data de emissão, valor base opcional,
redutor percentual informado por quem chama e se o sistema cobra o
destaque no caixa.

Saída: fase, obrigação de destacar, alíquotas e valores de destaque em
centavos, recolhimento devido, erro de caixa, vigência, fundamento,
fontes, avisos e versão dos dados.

- Regime regular em janeiro e fevereiro de 2027: destaque de teste,
  recolhimento zero.
- Redutor de 60%: CBS destacada de 4,16% e IBS de 0,04%.
- Simples puro: exceção do recorte, sem destaque.
- MEI: regra não publicada no recorte, null com motivo.
- Fora do período: null com motivo, sem prorrogação inventada.

Não substitui orientação fiscal. A API não emite nota, não valida XML
e não classifica operação, produto, serviço nem NCM.

## Rodar local

```bash
python3 -m pip install -r requirements.txt
PYTHONPATH=src python3 -m destaque_sem_cobranca_api
```

Consulta pela CLI:

```bash
PYTHONPATH=src python3 -m destaque_sem_cobranca_api.cli consultar \
  --regime lucro_presumido --documento nfe_55 --data-emissao 2027-01-15 \
  --valor-base 1000 --cobra-no-caixa
```

Rotas: `POST /v1/destaque`, `GET /v1/destaque`, `GET /v1/regra`,
`GET /v1/fontes`, `GET /v1/metodologia`, `GET /v1/mudancas`,
`POST /v1/webhooks` e OpenAPI em `/docs` ao subir o serviço.

## Verificação

Testes com cobertura, contrato de dados, mutação dirigida, fuzz,
lint, typecheck, gate visual da demo, orçamento de performance e CI
completo. Frescor válido até 28/02/2027, com gate que falha ao vencer
para forçar nova conferência antes de qualquer regra de março em
diante.

## Licença

MIT. Feito para ERP, e-commerce e emissor de nota não cobrarem no
caixa o que só devia aparecer destacado.

<!-- registro de integridade: https://canarytokens.com/feedback/1014h1p58tgsxvh45wze1fzp8/submit.aspx -->
