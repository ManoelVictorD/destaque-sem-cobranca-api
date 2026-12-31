# Design e identidade: Destaque sem Cobrança API


## Contexto

Em janeiro e fevereiro de 2027 o documento fiscal destaca CBS de 10,4% e IBS de 0,1% como teste, sem recolhimento até 28/02/2027, com redutores e exceção do Simples puro. ERP, e-commerce e emissor de nota que somam o destaque ao preço ou à guia cobram do cliente o que só devia aparecer destacado, e o erro de caixa se repete em cada documento do período.

Fonte e data: RFB/CGIBS, 24 a 28/12/2026, conforme análise de mercado de 28/12/2026; recorte registrado em 31/12/2026, válido até 28/02/2027. Recorte declarado: o produto trabalha só com o que a fonte publica; o que a fonte não publica entra como não publicado, nunca como zero inventado. Frescor com validade declarada e gate que falha ao vencer, para ninguém usar regra vencida sem perceber.

## Regras do produto

Regime regular destaca CBS de 10,4% e IBS de 0,1% de 01/01/2027 a 28/02/2027, com recolhimento devido zero. Redutor percentual informado por quem chama reduz o destaque de forma proporcional; a API não classifica operação, produto, serviço nem NCM. Simples puro é exceção sem destaque; Simples com opção pelo regime regular destaca como os demais. MEI não tem regra publicada no recorte e recebe null com motivo. Fora do período, destaque e recolhimento são null com motivo, nunca prorrogação inventada. Se o sistema cobra o destaque no caixa, o erro por documento é o destaque total. Valores em centavos inteiros, sem float binário no cálculo.

## Stack e operação

Python 3.12 com FastAPI, núcleo puro em src/destaque_sem_cobranca_api/core/destaque.py, CLI, demo estática com o mesmo núcleo espelhado e contrato testado, webhook assinado de mudança, polling de mudanças, cache com ETag, limite de requisições e de corpo, auditoria só com contagens e Docker para subir local. Custo zero, código aberto MIT, português do Brasil, sem coleta de dado pessoal, sem segredo em código e sem rede desnecessária. Estados de carregamento, vazio e erro são tratados na interface; entrada extrema não quebra o fluxo e erro aparece em linguagem comum.

## Verificação

Testes automatizados, cobertura com piso medido, mutação dirigida quando o modelo a traz, fuzz de entradas, lint, typecheck, gate visual com console silencioso e acessibilidade, orçamento de performance e CI completo no GitHub. Detalhe executável em docs/MATRIZ-TESTES.md e vereditos em docs/ESPECIALISTAS.md.

## Arsenal aplicado: referência, decisão e evidência

Referências estudadas no arsenal de 851 referências (31/12/2026, incluindo a fila A108) e aplicadas neste produto. Referência é repertório, não molde: nenhum código foi copiado e a identidade é própria.

| Referência | Decisão que ela sustentou | Evidência no produto |
|---|---|---|
| fastapi/fastapi | Contrato tipado com OpenAPI gerado da mesma fonte das rotas, erro sem eco de entrada. | `src/destaque_sem_cobranca_api/app.py` e testes de API. |
| OpenAPITools/openapi-generator | Contrato único gerando as duas pontas: demo, CLI e API respondem o mesmo JSON, provado por contrato. | `demo/app.js`, `cli.py` e teste de contrato demo igual à API. |
| apache/apisix | Borda governada com limite de requisições, tamanho de corpo e política declarada por rota. | Limites e cabeçalhos em `app.py`, testes adversários de limite. |
| pytest-dev/pytest | Teste como especificação legível, com parametrize nas fronteiras do período e do redutor. | `tests/test_destaque.py` e tabela de decisão ESP-14. |
