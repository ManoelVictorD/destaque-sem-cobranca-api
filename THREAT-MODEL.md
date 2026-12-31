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
