# Quando não há história / critério de aceite definido

Pode não existir história formal para toda tarefa. Nesse caso, não improvise critério nem aprove
sem parâmetro — siga esta ordem antes de auditar.

## Ordem de resolução

1. **Buscar ou solicitar critérios de aceite** para a tarefa — no documento de requisitos do
   projeto, se existir, ou pedindo a quem puder fornecê-los (mesmo retroativamente). A auditoria
   não deveria acontecer sem critério objetivo para comparar. Se não houver como obtê-los,
   sinalizar a lacuna explicitamente em vez de prosseguir calado.
2. **Conferir se existe fluxo mapeado** (ex.: sitemap/FigJam) para a tela/feature, e se o
   implementado bate com ele (todos os estados e exceções cobertos, nenhum caminho sem saída).
3. **Auditar fidelidade visual** (`references/fidelidade-visual.md`) e **uso correto de
   componente** (`references/checklist-componente.md`) independentemente de história — essas duas
   auditorias dependem só do frame Figma e do catálogo de componentes.

## Regra

Nunca aprovar alegando "não tinha critério definido, então não dá pra reprovar". Falta de
critério é motivo para buscar critério e fluxo mapeado antes do veredito, não para pular a etapa
ou aprovar por omissão.
