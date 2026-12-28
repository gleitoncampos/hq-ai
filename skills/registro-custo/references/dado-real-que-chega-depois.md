# Dado real que chega depois — print de tarefas e pacote de fechamento

## Print de tarefas concluídas (background tasks)

O usuário pode enviar um print da lista de tarefas em background (título, agente, status, duração,
tokens, usos de ferramenta). Ao receber:

1. Confirmar a qual assunto o print se refere antes de tocar em qualquer arquivo; o alvo é
   `<pasta-de-registro>/<assunto>.md`.
2. Ler os valores reais de cada linha (duração, tokens, usos de ferramenta).
3. Para cada linha, casar com uma entrada existente daquele assunto pelo agente + resumo da
   tarefa (aproximado, não precisa ser idêntico) + janela de tempo/ordem cronológica do dia.
4. Achou a entrada: preencher `Tokens gastos (real)`, `Duração real`, `Usos de ferramenta` e
   `Fonte do dado real: print de tarefas concluídas` — nunca sobrescrever o restante.
5. Não achou (agente não reportou, ou tarefa sem registro): criar entrada nova só com os dados do
   print (título como veio, agente, os três campos reais), sinalizando que nasceu direto do print,
   sem autorreporte do agente.
6. Ambiguidade real (duas tarefas parecidas do mesmo agente no mesmo dia, sem como distinguir):
   não adivinhar — sinalizar e listar as entradas candidatas.

## Pacote de fechamento de sessão

Pacote com tokens brutos, ponderados por atividade e atividades por agente (ex.: extraído via
skill `medir-consumo`): registrar como entrada normal, no mesmo formato de
`formato-da-entrada.md` — sem template separado. Usar `Fonte do dado real: fechamento de sessão`
(incluir o session-id no texto do campo é aceitável). Se quem fechou a sessão não conseguiu
extrair algum dos três dados, deixar isso na `Observação livre` em vez de inventar valor.
