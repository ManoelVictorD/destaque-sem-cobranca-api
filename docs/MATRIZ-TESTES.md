# Matriz de testes: Destaque sem Cobrança API

Em janeiro e fevereiro de 2027 o documento fiscal destaca CBS de 10,4% e IBS de 0,1% como teste, sem recolhimento até 28/02/2027, com redutores e exceção do Simples puro. ERP, e-commerce e emissor de nota que somam o destaque ao preço ou à guia cobram do cliente o que só devia aparecer destacado, e o erro de caixa se repete em cada documento do período.

Fonte e data: RFB/CGIBS, 24 a 28/12/2026, conforme análise de mercado de 28/12/2026; recorte registrado em 31/12/2026, válido até 28/02/2027.

| Camada | Cobertura | Comando |
| --- | --- | --- |
| Unidade | Fases de 2025 a 2030, reduções, administração pública, Simples, documento sem cronograma, arredondamento | `pytest tests/test_aliquota.py` |
| Integração HTTP | Rotas, ETag, cache, OpenAPI, erros sem eco, limites, webhook | `pytest tests/test_api.py` |
| Webhook e cache | URL recusada, HMAC, entrega e falhas, TTL | `pytest tests/test_webhook_cache.py` |
| Adversário de API | Injeção, XSS sem eco, SSRF codificado, CRLF, corpo gigante e malformado, método trocado, campo extra, limite de requisições | `pytest tests/test_adversario_api.py` |
| Falha de rede | Injeção de falha com proxy TCP local e toxics de latência, corte e timeout; retry com limite e degradação visível | `pytest tests/test_falha_rede.py` |
| Contrato | Demo igual API igual CLI nos casos centrais, snapshot de janeiro de 2027 | `pytest tests/test_cli_demo_dados.py` |
| Dados | Contrato de forma e domínio, frescor com validade, configuração | `python scripts/contrato_dados.py` |
| Mutação | Cinco mutantes da regra com quebra exigida | `python scripts/mutation_check.py` |
| Fuzz | Parser de entrada e URL de webhook com 6000 entradas | `python fuzz/fuzz_target.py` |
| Visual | Console zero, axe sem crítico nem sério, overflow nas larguras da matriz, estados e capturas | `python scripts/qa_visual.py` |
| Performance | Demo em gzip e núcleo p95 dentro do orçamento | `python scripts/perf_budget.py` |
| Carga | Cenário k6 da rota de consulta | `k6 run tests/carga.k6.js` |
| Segurança | CodeQL, Semgrep, gitleaks, TruffleHog, Socket, ZAP, SBOM e Scorecard | workflows do GitHub |
| Rollback | Drill exercitado com RTO medido | `python scripts/drill_rollback.py` |
