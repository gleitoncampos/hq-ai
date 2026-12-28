# Detectar a pasta do projeto e regras de edição por seção

## Detectar a pasta do projeto

Quem for manter o dossiê normalmente já está posicionado dentro da pasta do projeto correspondente. Antes de criar qualquer arquivo:

1. Verificar se já existe `DOSSIE_PROJETO.md` e/ou `CONTEXTO_RETOMADA.md` na pasta atual — se existir, é esse o dossiê a atualizar, nunca criar um segundo do zero.
2. Se não existir nenhum dos dois e não houver como confirmar com segurança qual é a pasta correta do projeto (ex: pasta genérica, múltiplos subprojetos, ambiguidade sobre qual é a raiz), **perguntar ao usuário** qual pasta usar em vez de assumir. Nunca criar o dossiê em local adivinhado.
3. Uma vez confirmada a pasta, criar os dois arquivos a partir dos templates, preenchendo só o que já é conhecido — deixar em aberto (não inventar) o que ainda não foi decidido/informado.

## Regras de edição por seção (`DOSSIE_PROJETO.md`)

- `00_CONTEXTO`, `01_OBJETIVOS`, `02_REGRAS`, `03_ARQUITETURA`, `07_AGENTES`, `08_REFERÊNCIAS`: editar in-place — refletem o estado mais atual do entendimento do projeto, não um log histórico.
- `04_DECISÕES`: só o que está em vigor. Cada decisão nova vira uma entrada `### DECISÃO XXX` (numeração sequencial, e o número nunca é reutilizado). A decisão que deixou de valer — revertida ou substituída — **sai daqui e entra em `DECISOES_SUPERADAS.md`**, ao lado do `DOSSIE_PROJETO.md`, com o texto íntegro, o número original, a data e o motivo; a decisão nova que a substitui fica aqui e diz qual número substitui. O arquivo nasce na primeira decisão que sair. Nunca riscar, nunca marcar como revertida e deixar no lugar. Conferir que a entrada chegou ao `DECISOES_SUPERADAS.md` antes de tirar o texto daqui.
- `05_TAREFAS`: editar in-place, movendo item entre Backlog / Em andamento / Revisão / Concluído conforme o reporte recebido.
- `06_ESTADO_ATUAL`: sempre sobrescrever com o estado mais recente (é um snapshot, não histórico) — mas antes de sobrescrever, jogar o conteúdo anterior relevante para o `CHANGELOG` se ele marcar uma entrega concluída.
- `CHANGELOG`: **append-only**, uma entrada por marco relevante (entrega concluída, decisão importante, mudança de escopo) — não por cada micro-ajuste. É também o destino do conteúdo que saiu do `06_ESTADO_ATUAL`.

