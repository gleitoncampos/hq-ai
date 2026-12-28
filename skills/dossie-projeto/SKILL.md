---
name: dossie-projeto
description: >-
  Use ao criar, atualizar ou consultar o dossiê de continuidade de um projeto — o arquivo que mora
  na pasta do próprio projeto e guarda contexto, decisões, arquitetura, tarefas e estado —, ao
  concluir etapa que vira registro nele, ao abrir sessão que retoma o projeto pelo dossiê, ao
  consolidar reporte de status de outro agente ou etapa, e quando perguntarem o que ele registra
  como decidido. NÃO use para log de custo e consumo de token (é `registro-custo`) nem para
  documentação de produto voltada a leitor externo.
---

# Dossiê de projeto — continuidade

Duas referências de modelo, sempre usadas juntas:

| Arquivo | Escopo |
|---|---|
| `references/modelo-dossie.md` | Estrutura completa do dossiê (contexto, objetivos, regras, arquitetura, decisões, tarefas, estado atual, agentes, referências, changelog) |
| `references/modelo-contexto-retomada.md` | Versão curta de retomada: o que ler no início de uma sessão nova para saber onde o projeto parou, sem o histórico da conversa anterior |

## Onde salvar

Projeto que declara outra nota canônica (ex.: `index.md` com a seção de retomada no topo) usa a
dele; este par vale sem declaração. Na raiz da pasta do projeto ativo:

- `DOSSIE_PROJETO.md` — cópia de `modelo-dossie.md`, preenchida e mantida.
- `CONTEXTO_RETOMADA.md` — cópia de `modelo-contexto-retomada.md`, resumo de retomada.
- `DECISOES_SUPERADAS.md` — guarda o que saiu de `04_DECISÕES`; `references/pasta-e-regras-de-edicao.md` diz quando nasce e o que leva.

## Criar vs. atualizar

- **Criar do zero**: só na primeira vez, quando nenhum arquivo do dossiê existe ainda.
- **Atualizar**: em todas as vezes seguintes. Nunca recriar por cima de um dossiê existente — perde o histórico de decisões.

## Detectar a pasta e editar por seção

Como confirmar a pasta certa (e por que nunca adivinhar) e as regras de edição de cada seção do
`DOSSIE_PROJETO.md`: `references/pasta-e-regras-de-edicao.md`.

**Regra que não desce: ninguém risca, e o que deixou de valer sai da seção viva.** O dossiê fica
limpo, objetivo e preciso, sem decisão revogada acumulada no lugar. O destino do texto que deixou de
valer, por seção, está na reference; mova na mesma passada e confira o destino no arquivo antes de
tirar o texto.

## Regras de edição para `CONTEXTO_RETOMADA.md`

Sempre sobrescrever (é resumo, não histórico). Curto o bastante para ser lido de uma vez no início
de uma sessão nova; se uma seção crescer, o detalhe vai para `DOSSIE_PROJETO.md` e aqui fica só o
essencial para retomar.

## Consolidar reportes de outros agentes/etapas

Cada agente/etapa, ao concluir uma tarefa, reporta a quem mantém o dossiê: o que foi feito,
arquivos/artefatos tocados e o que ficou pendente. Ao receber o reporte:

1. Atualizar `05_TAREFAS` (mover o item de status) e `06_ESTADO_ATUAL` no `DOSSIE_PROJETO.md`.
2. Se revelar decisão nova (técnica, de escopo ou de priorização), registrar em `04_DECISÕES`.
3. Se marcar entrega concluída de peso, adicionar entrada no `CHANGELOG`.
4. Atualizar `CONTEXTO_RETOMADA.md` (Estado Atual / Próxima Tarefa).
5. Nunca inventar detalhe não reportado — se faltar informação, deixar em aberto e sinalizar ao usuário.

## Por que o dossiê existe

Não depender de compactação automática de sessão longa para manter o contexto do projeto. Uma
sessão nova, ou um agente que entra no meio, lê `CONTEXTO_RETOMADA.md` (e, se precisar de
profundidade, `DOSSIE_PROJETO.md`) em vez de puxar o histórico da conversa anterior — menos janela
de contexto consumida ao retomar.
