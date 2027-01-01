# Runbook de operação: Destaque sem Cobrança API

Janela crítica declarada: janeiro e fevereiro de 2027, quando o
documento destaca CBS de 10,4% e IBS de 0,1% como teste e o
recolhimento devido é zero. Fora da janela, a resposta honesta é null
com motivo.

## Subida
`docker compose up` para a API local; demo pelo workflow de Pages a
partir de `demo/`. Antes de subir rode `pytest` e confira um documento
de cada regime: regular destaca, Simples puro é exceção, Simples com
opção pelo regime regular destaca, MEI recebe null com motivo porque o
recorte não publica regra para ele. Valores em centavos inteiros; se
aparecer float na resposta, pare a subida.

## Saúde e sinais
Frescor do dado em `data/regra-destaque.json` com validade até o fim
da janela; vencido, o CI reprova. Uptime horário na demo e no
security.txt. Sinal perigoso número um: consumidor somando o destaque
ao preço ou à guia. A resposta separa destaque de recolhimento para
isso ser detectável; relato de cobrança indevida vira incidente de
produto, com reprodução por regime e data.

## Diagnóstico
Destaque zerado em janeiro: confira regime e data da emissão antes de
suspeitar do cálculo em `src/destaque_sem_cobranca_api/core/destaque.py`.
Redutor informado reduz proporcionalmente; a API não classifica
operação nem NCM, então divergência de classificação é do emissor.
Demo divergente da API reprova no contrato testado; corrija a fonte,
não a página.

## Rollback
Regra publicada errada dentro da janela: reverta o commit na main,
republique a demo e dispare o webhook de mudança assinado. Documento
já emitido com destaque cobrado não se corrige por rollback de código:
registre o período afetado na issue para o consumidor tratar no
fiscal. O drill de rollback do CI prova a reversão técnica.

## Escalação
Canal privado para segurança; norma nova da RFB ou do CGIBS escala
para atualização de dado com fonte e data, nunca prorrogação inventada
da janela. Mantenedor fecha o incidente só com API, demo e contrato
concordando e o período afetado nomeado.
