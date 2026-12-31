# ADR 0001: decisões do Destaque sem Cobrança API

Decisão: núcleo de regras puro e testável, interface separada, fonte e data em cada fato, frescor com gate, custo zero e identidade própria. Contexto: Em janeiro e fevereiro de 2027 o documento fiscal destaca CBS de 10,4% e IBS de 0,1% como teste, sem recolhimento até 28/02/2027, com redutores e exceção do Simples puro. ERP, e-commerce e emissor de nota que somam o destaque ao preço ou à guia cobram do cliente o que só devia aparecer destacado, e o erro de caixa se repete em cada documento do período.

Fonte e data: RFB/CGIBS, 24 a 28/12/2026, conforme análise de mercado de 28/12/2026; recorte registrado em 31/12/2026, válido até 28/02/2027.
