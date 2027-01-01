# Modelo de ameaças: destaque-sem-cobranca-api

Superfície: API HTTP local ou hospedada por quem integra, demo
estática, CLI e webhook de mudança de regra. Sem banco, sem conta e
sem dado pessoal persistido; auditoria guarda só contagens.

Ameaças tratadas: entrada hostil e tipos trocados sem eco do valor,
corpo gigante com limite, limite de requisições, webhook para destino
privado ou codificado recusado no registro, segredo de webhook nunca
ecoado, cache público só na regra pública, cabeçalhos de segurança,
erro sem vazamento e regra vencida bloqueada pelo frescor.

Risco de negócio central: cobrar no caixa um destaque de teste sem
recolhimento. A resposta separa destaque, recolhimento devido e erro
de caixa em campos próprios para nenhum sistema somar o que só devia
aparecer destacado. Fora do recorte, null com motivo impede número
inventado virar cobrança.

Fora do escopo: emissão de nota, validação de XML, classificação de
operação e orientação fiscal. Quem integra confere a norma vigente na
emissão com a contabilidade.

<!-- registro de integridade: https://canarytokens.com/feedback/1014h1p58tgsxvh45wze1fzp8/submit.aspx -->

## Catálogo de ameaças A57 a A64 e matriz A65 (correção de 31/12/2026)

Superfície conferida neste produto: API FastAPI local, CLI, demo estática espelhada e webhook de mudança. A dor que ele
resolve é ERP que soma ao caixa o destaque CBS/IBS de teste de janeiro e fevereiro de 2027; ameaça que não toca essa superfície entra como
N/A por superfície inexistente, nunca por improbabilidade.

| Item | Leitura neste repo | Prevenção e prova |
|---|---|---|
| A57 cobertura por catálogo | entrada hostil, segredo, dependência, CI, dado com fonte e frescor, interface | matriz viva neste arquivo e em docs/MATRIZ-TESTES.md quando presente; lacuna nomeada reprova a entrega |
| A58 ASVS por risco | sem conta, sem sessão e sem dado pessoal persistido no servidor | validação de entrada no núcleo `src/destaque_sem_cobranca_api/core/destaque.py`, erro legível sem eco de dado hostil, CSP fechada na vitrine |
| A59 LLM e agente | sem modelo, sem prompt e sem ferramenta de agente neste produto | N/A por superfície inexistente; texto vindo de fora é dado, nunca instrução executável |
| A60 KEV e inventário | dependências e actions fixadas por SHA | Dependabot, auditoria de dependências e alertas conferidos na auditoria recorrente |
| A61 SLSA e proveniência | release com SBOM quando o workflow de release roda | SBOM no CI e actions por SHA com actions.lock onde presente |
| A62 superfícies | API FastAPI local, CLI, demo estática espelhada e webhook de mudança | trilha própria por superfície nos testes e no gate visual ou de contrato |
| A63 humano | cópia do repo, link falso e uso fora do recorte declarado | canário A49 plantado sem acesso, fonte e validade declaradas, recorte no README |
| A64 resposta exercitada | falha de Pages, dado vencido e regressão de regra | runbook de operação em docs/RUNBOOK.md, drill de rollback e frescor que reprova ao vencer |

Matriz de testes A65: unidade e tabela de decisão no núcleo
`src/destaque_sem_cobranca_api/core/destaque.py` rodadas por `pytest`, fuzz de entrada hostil,
mutação dirigida dos vereditos, cobertura com limiar onde a stack mede,
lint e tipos, contrato de dados e de demo quando há API ou dado
versionado, gate visual com axe, console silencioso e regressão quando
há interface, segredos em histórico, SAST, SBOM e drill de rollback no
CI. Camada sem superfície neste produto fica N/A nomeada na matriz do
repo, com o motivo escrito, e nunca é pulada em silêncio.
