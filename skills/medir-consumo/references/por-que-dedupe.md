# Por que o dedupe por `message.id` vem antes de qualquer soma

## O que o transcript grava

Um turno do assistente não é uma linha. O `.jsonl` grava **uma linha por bloco de conteúdo** do
mesmo turno — um bloco `thinking`, um `tool_use`, um `text` viram três linhas `assistant` —, e
**todas repetem o objeto `usage` daquele turno**. Somar linha a linha conta o mesmo consumo tantas
vezes quantos blocos o turno teve.

## O fator medido

Em sessões reais auditadas, a soma sem dedupe deu entre **1,54x e 2,34x** o valor correto. Não é
margem de erro: é um fator que varia com o estilo da sessão (muito raciocínio e muita chamada de
ferramenta inflam mais). Como o fator **varia**, o erro não se corrige por constante depois: ou se
agrupa por `message.id`, ou o número está errado sem conserto na saída.

## Independente por arquivo

Cada arquivo tem a própria sequência de `message.id`. Deduplicar tudo concatenado é o segundo jeito
de errar: pode descartar turno legítimo de subagente. Ordem correta: deduplicar o principal,
deduplicar cada subagente, somar os totais.

## A reserva `uuid`, e o que ela custa

Linha com `usage` e **sem** `message.id` cai na reserva: o `uuid` da própria linha, para não
descartar consumo. **O preço:** `uuid` é por linha, não por turno. Se a maioria das linhas vier sem
`message.id`, a reserva vira "um turno por linha" — **zero dedupe**, sem avisar.

Medido em transcripts reais: 0 de 6.809 linhas com `usage` estavam sem `message.id`. Por isso a
reserva fica — e por isso é contada e declarada: reserva que dispara sem aparecer é a inflação
voltando pela porta dos fundos.

## O resumo do subagente não é fonte

O número de consumo autorreportado no texto que o subagente devolve é **texto**, não medição. A
fonte é o `usage` do `.jsonl` daquele subagente, já deduplicado. Somar os dois é dupla contagem;
preferir o texto é trocar medição por autorrelato.

## O erro que já aconteceu

Um total foi reportado como 80.098.488 quando a soma das seis linhas dava 81.098.488 — erro de
transcrição, não de dedupe. A disciplina que evita os dois é a mesma: **recalcular do zero** a cada
reprocessamento, e nunca reancorar no número de uma rodada anterior, mesmo já "conferido".
