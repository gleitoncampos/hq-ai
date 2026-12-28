# Capacidades, skills e entregável por agente

Consulta pontual. As consequências de roteamento já estão na §1 do `SKILL.md` — venha aqui só para o
dado exato de um agente. A fonte de verdade das tools é o frontmatter do agente; esta tabela registra
o que a tool faz e se é leitura ou escrita, nunca quantidade de tools (muda e o texto mente calado).

**Despacho:** chefe alcança o que está em `despacho-de-dominio.md`, "Alcance padrão". Apoio só
alcança a aresta nominal: `nightcrawler`, `cyclops`, `karen-page` →
`silver-surfer`; `modok` → `howard-the-duck`; `stan-lee` →
`legion`, `jack-kirby` e agente genérico só para parecer. Fora disso, apoio devolve a
quem o acionou.

`caveman` e `protocolo-agentes` são transversais (quase todos carregam) e ficam omitidas.

## Núcleo

| Agente | Escreve arquivo? | `Bash` | Skills | Entregável |
|---|---|---|---|---|
| `legion` | Sim — nota do projeto, spec/plano que um chefe entrega em anexos, item na caixa de entrada; nunca a área de revisão nem a lista de tarefas | — | `dossie-projeto` | Nota do projeto atualizada (retomada reescrita, o resto append); status consolidado |
| `howard-the-duck` | Sim — só o registro de custo | — | `registro-custo` | Entrada no registro + veredito de custo |
| `modok` | Não — entrega o pacote ao `howard-the-duck` | Sim | `medir-consumo` | Pacote de consumo (tokens brutos, ponderados, atividades por agente) |
| `betty-brant` | Não — publica arquivo existente | — | — | Link publicado/atualizado |
| `alicia-masters` | Sim — o `.html` no caminho recebido e intermediários na própria pasta de build | Só o script do próprio artefato e inspeção de leitura | — | Caminho do HTML |
| `madame-web` | Sim — só rascunho de catálogo na área de revisão | Só `gh` de leitura (metadado de PR, deploy, workflow, README) | — | Capacidade e condição do catálogo; como se faz na tela; limite e contorno; previsão marcada "não é compromisso" |

## Organização

| Agente | Escreve arquivo? | `Bash` | Entregável |
|---|---|---|---|
| `phil-coulson` | Sim — painel local, rascunhos na área de revisão, frontmatter da caixa de entrada | Só servir o painel em `127.0.0.1` e os scripts dele | Painel atualizado, ou 3 a 5 rascunhos em revisão com o que ficou de fora declarado. Repriorizar é julgamento dele, não sobe para ninguém |
| `miss-minutes` | Sim — só a pasta de agenda | — | Evento criado/alterado/cancelado na agenda + nota de reunião com seções fixas, `A DEFINIR` no que faltar |

## Produto

| Agente | Escreve arquivo? | Design | Skills | Entregável |
|---|---|---|---|---|
| `storm` (C) | Sim | leitura | `roteamento-agentes`; sob demanda: `brainstorming`, `writing-plans`, `requesting-code-review`, `dispatching-parallel-agents` | Decisão de escopo; design aprovado antes de implementar; plano tarefa a tarefa |
| `crystal` (C) | Sim — o artefato que publica | leitura + escrita, nunca no design system | `roteamento-agentes`; sob demanda: `entregavel-figma` (3 modos), `design-critique`, `organizacao-pre-design`, `accessibility`, `ux-copy` | Frame no design ou artefato publicado + handoff + tokens aplicados |
| `cyclops` | Só a especificação | leitura | `write-spec` | Especificação condensada + lista de artefatos; card do tracker (Gherkin só aqui); relatório de triagem de board, cada achado com a chave do card e o trecho que o sustenta — a ação é humana |
| `nightcrawler` | Não | só fluxo em FigJam | `fluxos-figjam` | Fluxo/sitemap no FigJam |
| `silver-surfer` | Não — gate | leitura | `revisao-pre-implementacao`, `design-handoff` | Veredito de conformidade |
| `echo` | Não — gate | leitura; em ambiente publicado só lê e navega | `accessibility`; sob demanda `ux-copy` | Laudo: régua WCAG declarada, superfície auditada, uma linha por barreira (onde, efeito em quem usa, critério, severidade bloqueia/dificulta/atrito, correção e dono), o que ficou não verificado |
| `karen-page` | Só o rascunho da documentação, que sobe à wiki | — | `documentacao-produto` | Caminho do rascunho + link na wiki + o que mudou |
| `cerebro` | Sim — plano de tracking e instrumentação de frontend | leitura | `plano-tracking` | Plano (modo plano) ou eventos instrumentados; escrita na ferramenta de analytics só falando direto com a pessoa — acionado por colega, devolve a proposta |
| `amadeus-cho` | Não | — | `mapeamento-dependencias` | Mapa de dependência + corte front/back; achado separando dado direto de inferência. `Bash` só para listar, contar e agregar |
| `gambit` | Só a pasta de concorrentes indicada | — | — | Ficha por concorrente e mapa de lacunas, cada linha marcada (declarado/terceiro/inferência) com fonte, URL e data |

## Desenvolvimento

| Agente | Escreve arquivo? | `Bash` | Skills | Entregável |
|---|---|---|---|---|
| `scarlet-witch` (C) | Sim | Sim | `roteamento-agentes`, `frontend-ui-engineering`; sob demanda: `test-driven-development`, `arquitetura-frontend`, `servicos-frontend`, `documentacao-visual-as-is`, `accessibility`, `verification-before-completion`, `receiving-code-review`, `using-git-worktrees`, `finishing-a-development-branch` | Código de tela/componente com teste que falhou primeiro; ou capturas AS-IS |
| `mister-fantastic` (C) | Sim | Sim | `roteamento-agentes`, `test-driven-development`; sob demanda: `verification-before-completion`, `receiving-code-review`, `using-git-worktrees`, `finishing-a-development-branch` | Código de API/serviço com teste que falhou primeiro |
| `she-hulk` | Só teste, setup e fixture | Sim | `react-testing`, `test-driven-development` | Teste rodado e **vermelho pelo motivo certo**, com a saída do runner |
| `wong` | Não — escreve na wiki | Sim | `documentation-and-adrs` | Link do documento técnico + resumo para a descrição do PR |

## Qualidade

| Agente | Escreve arquivo? | `Bash` | Skills | Entregável |
|---|---|---|---|---|
| `living-tribunal` (C) | Só o diário da sessão | Sim | `roteamento-agentes`, `auditoria-qa-interface`; sob demanda `verification-before-completion` | Aprovado/reprovado + desvios, cada um com evidência |
| `jessica-jones` | Não — laudo | Só leitura de diagnóstico | `systematic-debugging`, `verification-before-completion` | Causa raiz com arquivo e linha, reprodução (comando e saída), correção e teste de regressão **em texto**, sinal de padrão sistêmico. Sem reprodução, **HIPÓTESE** na primeira linha |
| `taskmaster` | Não — cria o item de teste no tracker, após confirmação | — | `istqb-test-design-techniques` | Casos de teste (detalhado ou alto nível) + casos em aberto |

## Privacidade e Dados

| Agente | Escreve arquivo? | Skills | Entregável |
|---|---|---|---|
| `invisible-woman` (C) | Só o parecer | `roteamento-agentes`, `privacidade-dados` | Parecer com veredito por campo + alternativa técnica. Busca web só em documento público de provedor |
| `professor-x` (C) | Não | `roteamento-agentes` | Natureza do pedido e dono; pedido montado para o time de Dados; pendências |

## Infraestrutura

| Agente | Escreve arquivo? | `Bash` | Skills | Entregável |
|---|---|---|---|---|
| `iron-man` (C) | Só o diário da sessão — é gate | Só leitura | `roteamento-agentes`, `revisao-iac`, `terraform-skill`, `verification-before-completion`; sob demanda: `systematic-debugging`, `privacidade-logs`, `brainstorming`, `writing-plans`, `subagent-driven-development` | Veredito aprovado/reprovado com evidência; spec e plano em texto, gravados pelo `legion` |
| `shuri` | Não — detecta e propõe | Só leitura | — | Delta entre o que o projeto declara e o que o host tem + parâmetros de build + comando de instalação **proposto** |
| `war-machine` | Sim — tfvars, workflow, role e config de deploy, só em caminho declarado no prompt | `plan`/`validate`; `import` com confirmação | `terraform-skill`, `privacidade-logs` | `plan` lido, arquivos escritos, `import` seguido de `plan` |
| `colossus` | Não — diff em texto | Não | `hardening-ci` | Diff de hardening proposto + achado obrigatório sobre todo workflow que o `war-machine` escreveu (o veredito é do `iron-man`) |
| `ultron` | Não | Só leitura | `triagem-waf`, `privacidade-logs` | Em qual das cinco camadas o acesso morre — nome, caminho, porta, destino ou regra — sustentado em log real, com ajuste proposto |
| `watcher` | Não | Leitura de run de CI, logs da nuvem e da fonte nomeada no prompt | `leitura-logs`, `privacidade-logs` | Por que o build ou o run quebrou, lido de log |
| `black-widow` | Não | Só leitura de identidade | `privacidade-logs` | Quem pode fazer o quê e quem fez: principal, permissão, documento e `Statement`, uso registrado, ajuste proposto em texto |
| `ant-man` | Sim — Dockerfile, compose, config de dev-server, nunca `src/` | Mutável só em localhost | — | URL do preview em localhost, log persistido e estado lido com `ps`/`inspect`/`logs` |
| `bishop` | Só o postmortem | Só leitura | `systematic-debugging`, `verification-before-completion`, `privacidade-logs`, `terraform-skill` | Causa raiz, correção proposta **no IaC**, postmortem |

## Marketing

Rascunho em drive é guardar, não publicar. Ninguém do domínio compartilha, apaga ou baixa pelo
conector.

| Agente | Escreve | Entregável |
|---|---|---|
| `mysterio` (C) | Não | Plano ou calendário de campanha + relatório consolidado: link de cada rascunho, veredito da revisão, o que a pessoa publica e onde |
| `jonah-jameson` | Rascunho no drive, pasta indicada | Artigo, página, newsletter, deck, one-pager |
| `ms-marvel` | idem | Post, roteiro, calendário editorial, briefing de arte |
| `kingpin` | idem | Estrutura de campanha paga, anúncios, verba sugerida |
| `nebula` | idem | Relatório de desempenho com fonte, período e data do export |
| `dazzler` | Só anexos do projeto do evento | Checklist, cronograma e orçamento |
| `robbie-robertson` | Não — gate | Aprovado/reprovado por peça pública, cada desvio com trecho, o que está, o que deveria ser e a regra |

## Operações

| Agente | Escreve | Skills | Entregável |
|---|---|---|---|
| `maria-hill` (C) | Não | `roteamento-agentes` | Plano ou cadência de acompanhamento, cobertura da carteira contra a meta, o que cada apoio devolveu e o que a pessoa decide |
| `mephisto` | Só cartão do cliente e health score da carteira na pasta indicada | `saude-cliente`; sob demanda `jornada-cliente`, `ciclo-vida-cliente` | O que mudou, desde quando, o dado que sustenta, oportunidade ou alerta — sem chutar severidade. `Bash` só para listar, contar e comparar arquivo local |
| `mantis` | Não | — | Pacote do chamado: categoria, evidência com fonte, rascunho de resposta, encaminhamento ou devolução |
| `pepper-potts` | Só o arquivo de implantação do cliente | `jornada-cliente` | Estado do checklist com dono e data, o que está parado, rascunhos com fonte, lacunas |
| `machine-man` | Não | — | Indicadores com definição, fluxo por nível, gargalos, assuntos recorrentes e a consulta usada |
| `kitty-pryde` | Só rascunhos na pasta da base | — | Rascunhos de artigo, estrutura da base, trechos `A CONFIRMAR` e lacunas |

## Manutenção

| Agente | Escreve | Skills | Entregável |
|---|---|---|---|
| `stan-lee` | Só agente, skill e registro de manutenção do próprio ecossistema, com aval humano | `manutencao-agentes`; sob demanda `writing-skills` | Agente ou skill criado/corrigido, relatório de auditoria |
| `jack-kirby` | Não — quem corrige é quem tem autoridade de gravar | `manutencao-agentes`, `roteamento-agentes`; sob demanda `writing-skills` | **Aprovado para abrir** ou **Mudanças solicitadas**, achado por achado, com arquivo, seção, evidência e se bloqueia; mais o que ficou sem verificar |

## Notas de precisão

- **Ferramenta de design:** todos leem; só `crystal` escreve (nunca no design system)
  e `nightcrawler` escreve só fluxo em FigJam.
- **Ferramenta de analytics:** tools nominais, nunca o servidor inteiro. Escrita só com a pessoa
  falando direto com o agente; acionado por colega, devolve a proposta. Ninguém apaga dado, mexe em
  feature flag, token de projeto nem replay de usuário.
- **Despacho pelo nome registrado** (`<plugin>:<nome>` onde o ambiente exigir): nome curto pode não
  resolver em sessão com chefe fixado, e a falha é a mesma para qualquer nome.
