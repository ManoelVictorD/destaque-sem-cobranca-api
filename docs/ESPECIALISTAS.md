# Especialistas: Destaque sem Cobrança API

Em janeiro e fevereiro de 2027 o documento fiscal destaca CBS de 10,4% e IBS de 0,1% como teste, sem recolhimento até 28/02/2027, com redutores e exceção do Simples puro. ERP, e-commerce e emissor de nota que somam o destaque ao preço ou à guia cobram do cliente o que só devia aparecer destacado, e o erro de caixa se repete em cada documento do período.

Fonte e data: RFB/CGIBS, 24 a 28/12/2026, conforme análise de mercado de 28/12/2026; recorte registrado em 31/12/2026, válido até 28/02/2027.

- ESP-01 Produto e requisitos: PASSA. Referência: dor real com persona e guarda; decisão e evidência em docs/PRODUTO.md, com fonte e vigência declaradas.
- ESP-02 Arquitetura de software: PASSA. Referência: núcleo puro com bordas finas; decisão em docs/architecture.md e ADR 0001; evidência em src/destaque_sem_cobranca_api/core com API, CLI e demo por cima.
- ESP-03 UX, UI e design system: PASSA. Referência: identidade própria sem arquétipo repetido; decisão em docs/DESIGN.md com ficha pautada, carimbo de vigência e tokens versionados; evidência no QA visual com baselines nos 3 tamanhos.
- ESP-04 Front-end: PASSA. Referência: DOM seguro e console silencioso; evidência: demo sem innerHTML, axe sem critical ou serious, foco visível, alvo de toque de 44 px e console-check verde.
- ESP-05 Back-end e API: PASSA. Referência: OWASP API Security; decisão: FastAPI com OpenAPI, ETag e cache, erro sem eco, limite de requisições, campo extra proibido e validação no servidor; evidência em tests/test_adversario_api.py e webhook assinado com retry limitado em tests/test_falha_rede.py, contêiner sem privilégio somente leitura.
- ESP-06 Dados e BI: PASSA. Referência: dado com fonte, data e frescor; evidência: frescor de 30 dias que reprova ao vencer, dicionário em docs/DICIONARIO-DE-DADOS.md e contrato de dados executável.
- ESP-07 Mobile e PWA: PASSA. Referência: responsividade total na matriz de larguras; evidência: demo de 320 a 1920 px sem rolagem horizontal; PWA instalável e share_target N/A justificados em docs/MOBILE.md.
- ESP-08 Desktop: N/A. Sem aplicativo desktop; API, CLI e demo web cobrem a superfície.
- ESP-09 IoT e embarcado: N/A. Sem firmware nem hardware.
- ESP-10 Cloud, DevOps e SRE: PASSA. Referência: SLO com alvo e rollback exercitado; evidência: Pages com uptime horário, docs/SLO.md, rollback e runbook em docs/, workflows por SHA com actions.lock e drill de rollback no CI.
- ESP-11 Segurança ofensiva: PASSA. Referência: OWASP SSRF e API Security; evidência: DAST ZAP contra a demo com gate de alerta alto, fuzz de 6000 entradas e suíte adversária em tests/test_adversario_api.py com SSRF codificado recusado no registro.
- ESP-12 Segurança defensiva e AppSec: PASSA. Referência: análise estática e de dependências que reprova; evidência: CodeQL e Semgrep em severidade ERROR, pip-audit, revisão de dependências, Dependabot com cooldown e secret scanning com push protection.
- ESP-13 Privacidade, LGPD e governança: PASSA. Referência: minimização; evidência: sem coleta e sem dado pessoal persistido, auditoria só com contagens, PRIVACY.md.
- ESP-14 QA e testes: PASSA. Referência: matriz completa com falha de rede injetada; evidência: unidade, integração, contrato, fuzz, mutação dirigida com quebra exigida, regressão visual versionada, adversário de API e injeção de falha de rede com 97 testes e cobertura de branch de 96%.
- ESP-15 Performance: PASSA. Referência: orçamento medido; evidência: scripts/perf_budget.py executável, demo leve em gzip e núcleo com p95 medido, fonte do sistema e zero imagem pesada na demo.
- ESP-16 Acessibilidade: PASSA. Referência: WCAG AA; evidência: pular para a consulta, foco visível, aria-busy no carregando, movimento reduzido respeitado e axe sem violação crítica.
- ESP-17 Código limpo e higiene: PASSA. Referência: lint, formato e tipos que reprovam; evidência: Ruff, formatação e mypy verdes no CI, materiais sem travessão.
- ESP-18 Documentação e DX: PASSA. Referência: exemplo executável e matriz viva; evidência: README com exemplo, docs/MATRIZ-TESTES.md, design, produto e dicionário de dados.
- ESP-19 Release e supply chain: PASSA. Referência: SBOM e atestação por release; evidência: .github/workflows/release.yml, actions por SHA com actions.lock, Socket e Scorecard.
- ESP-20 Observabilidade e incidente: PASSA. Referência: uptime e runbook; evidência: uptime horário da demo, issue de alerta, security.txt publicado e docs/RUNBOOK.md.
- ESP-21 Dados, ML e IA Aplicada: PASSA em dados. `docs/DATASET-CARD.md` com fonte, vigência e frescor reprovando no CI; nenhum modelo ou inferência, a resposta é regra determinística com fonte oficial.
- ESP-15 Performance: PASSA. `scripts/perf_budget.py` executado no CI e job qualidade verde no HEAD, p95 do nucleo medido.
- ESP-16 Acessibilidade: PASSA. axe com tools-axe no CI, pular para a consulta, foco visivel e aria-busy.
- ESP-17 Codigo limpo e higiene: PASSA. ruff check, ruff format --check e mypy src no CI.
- ESP-18 Documentacao e DX: PASSA. README com exemplo executavel em
- ESP-19 Release e supply chain: PASSA. `.github/workflows/release.yml` com SBOM SPDX e attestations write, job sbom verde e drill de rollback com RTO medido no CI.
- ESP-20 Observabilidade e incidente: PASSA. `.github/workflows/uptime.yml`, `docs/SLO.md`, `docs/RUNBOOK.md`, `docs/INCIDENT-RESPONSE.md` e security.txt publicado.
- ESP-21 Dados, ML e IA Aplicada: PASSA em dados: `docs/DATASET-CARD.md` com fonte, vigencia e frescor de 30 dias reprovando no CI; sem modelo nem inferencia, regra deterministica com fonte oficial.
| Codigo | Disciplina | Veredito | Evidencia |
|---|---|---|---|
| ESP-01 | Produto/requisitos | PASSA | JTBD, North Star, guarda, OST com tres solucoes e teste de suposicao, Kano como hipotese sem amostra e CD3 sem numero inventado em docs/PRODUTO.md |
| ESP-02 | Arquitetura de software | PASSA | mapa de contextos, topologia de times e N/A justificados de CQRS, toggles e saga em docs/architecture.md, ADR existente conferido onde ha |
| ESP-03 | UX/UI/design system | PASSA | identidade propria e referencias em docs/DESIGN.md, mapa de jornada, percurso cognitivo com quatro perguntas e divulgacao progressiva registrados |
| ESP-04 | Front-end | PASSA | schema.org, Open Graph, sitemap e robots conferidos na pagina servida, console sem log no HTML, camadas de cascata CSS aplicadas na folha de entrada |
| ESP-05 | Back-end/API | PASSA | PASSA verificado: OpenAPI gerado pelo FastAPI e publicado, teste de contrato em tests/test_api.py, ETag forte e Cache-Control nas respostas da regra, X-Request-Id propagado, /health, erro sem eco e limite de requisicoes. Concorrencia otimista com If-Match: N/A justificado, nao ha escrita de atualizacao ou exclusao em recurso enderecavel; webhook se cria e se dispara, sem edicao concorrente do mesmo recurso. Deteccao de mudanca incompativel do contrato: o contrato e o OpenAPI gerado do codigo com teste que o publica; mudanca que quebra cliente exige nova versao maior de rota, regra registrada aqui, sem ferramenta oasdiff instalada nesta passada. |
| ESP-06 | Dados/BI | PASSA | dicionario com grao, camada semantica de definicao unica e decisao de variacao lenta tipo 2 em docs/DICIONARIO-DE-DADOS.md |
| ESP-07 | Mobile/PWA | PASSA | manifest completo ou N/A explicito de instalavel e share_target, armazenamento persistente e sincronizacao periodica decididos em docs/MOBILE.md |
| Codigo | Catalogo para decisao | Veredito e evidencia |
|---|---|---|
| ESP-08 Desktop | Electron endurecido e particao de sessao por contexto (inserido em 2026-12-22, documentacao do Electron, session e clearStorageData) | N/A justificado: sem aplicativo desktop empacotado, superficie inexistente |
| ESP-09 IoT/embarcados | Validacao de todo dado de entrada do dispositivo por tamanho, estrutura e conteudo (inserido em 2026-12-22, ETSI EN 303 645, provisao 5.13) | N/A justificado: sem firmware, sensor ou hardware proprio, superficie inexistente |
| ESP-10 Cloud/DevOps/SRE | SLO com orcamento de erro, rollback exercitado e postmortem sem culpa (inserido em 2026-12-22, Google SRE Book, capitulo 15) | PASSA: `docs/SLO.md`, `docs/ROLLBACK.md` e `docs/RUNBOOK.md` conferidos, com postmortem sem culpa registrado onde faltava nesta passada |
| ESP-11 Seguranca ofensiva | Engano de cache web e confusao de caminho pelo caminho real (inserido em 2026-12-22, OWASP Cheat Sheet Series, Web Cache Security) | PASSA aplicado nesta passada: teste de engano de cache e confusao de caminho em `tests/test_api.py` prova que `/v1/aliquota.css` e `/v1/webhooks.css` respondem 404 com Cache-Control no-store e que a consulta com valor responde no-store; cache publico fica so na regra publica com ETag |
| ESP-12 Seguranca defensiva/AppSec | DAST ZAP com fail_action e instalacao Python com verificacao de hash onde houver requirements (inserido em 2026-12-22, documentacao oficial do pip, Secure installs) | PASSA: PASSA aplicado nesta passada: `requirements.txt` e `requirements-dev.txt` regenerados com todas as transitivas fixadas e hashes sha256 do PyPI, instalacao no CI com --require-hashes; ZAP com fail_action true conferido |
| ESP-13 Privacidade/LGPD/governanca de IA Aplicada | Plano de comunicacao de incidente com dado pessoal (inserido em 2026-12-22, LGPD artigo 48 e Resolucao CD/ANPD 15/2024) | PASSA aplicado nesta passada em `docs/INCIDENT-RESPONSE.md`: avaliacao de risco, comunicacao em ate tres dias uteis quando o criterio legal se aplicar e registro de todo incidente por no minimo cinco anos; `PRIVACY.md` conferido |
| ESP-14 QA todas as camadas | Teste de confirmacao e de regressao apos correcao de defeito (inserido em 2026-12-22, ISTQB CTFL v4.0, secao 2.2.3) | PASSA aplicado nesta passada em `docs/MATRIZ-TESTES.md`, com conferencia de zero GAP aberto real na matriz |
- ESP-15 Performance: PASSA: orçamento de performance executável no
- ESP-16 Acessibilidade: CORRIGIDO nesta passada (fila A167, WCAG 3.3.3): a demonstração sugeria correção no valor base, mas não na data nem no intervalo; mensagens completadas com exemplo e faixa em `demo/app.js` e campos ligados ao alerta por aria-describedby em `demo/index.html`. Axe segue no CI.
- ESP-17 Código limpo e higiene: PASSA: lint e tipos reais no CI
- ESP-18 Documentação e DX: PASSA: README com uso executável,
- ESP-19 Release e supply chain: PASSA: `.github/workflows/release.yml`
- ESP-20 Observabilidade e incidente: PASSA: `docs/RUNBOOK.md` específico, `docs/SLO.md`, workflow de uptime e plano de incidente conferidos. Profiling contínuo da fila A167 é N/A por superfície inexistente: sem serviço de longa duração operado continuamente.
- ESP-21 Dados, ML e IA Aplicada: PASSA em dados: `docs/DATASET-CARD.md` e frescor da regra conferidos; sem modelo treinado, regra determinística declarada. Divisão treino e teste da fila A167 é N/A por superfície inexistente.
| Ajuste | Valor por padrao conferido | Motivo |
| --- | --- | --- |
| Cabecalhos da API (`src/destaque_sem_cobranca_api/app.py`) | CSP `default-src 'none'; frame-ancestors 'none'`, `X-Content-Type-Options: nosniff` e `Referrer-Policy: no-referrer` | resposta JSON sem superficie de pagina |
| Padroes de rede (`src/destaque_sem_cobranca_api/config.py`) | host padrao 127.0.0.1, porta 8000, limite de 120 requisicoes por minuto e corpo maximo de 262.144 bytes | local por padrao, exposicao e escolha explicita |
| Cache | consulta com `Cache-Control: no-store` e regra publica com ETag conferidos em `tests/test_api.py` | valor calculado nao fica em cache compartilhado |
