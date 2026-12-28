---
name: roteamento-agentes
description: Use quando for planejar uma demanda real no ecossistema de agentes e precisar decidir quem aciona quem, em que ordem e com que critério de pronto — inclusive quando o plano depende de quem pode despachar, escrever arquivo ou rodar `Bash`, quando uma skill só faz sentido depois de outra, ou ao montar a delegação de um pipeline inteiro. NÃO use para pergunta solta de quem faz o quê (a fronteira do chefe do domínio responde) nem para modo de comunicação e reporte entre agentes (é da `protocolo-agentes`).
---

# Roteamento de agentes

Responde "**quem eu aciono, em que ordem, e o que peço a cada um?**". Depende do elenco de agentes
instalado — não é agnóstica ao elenco.

**`references/`:** `capacidades-por-agente.md` (tools, quem escreve arquivo, skills e entregável de
cada agente) · `ordem-entre-skills.md` (regras de ordem, com motivo) · `decisoes-de-desenho.md`
(por que medição, publicação e definições têm caminho indireto; granularidade de chamada × PR) ·
`despacho-de-dominio.md` (**alcance do chefe, oráculo antes do código, tamanho de domínio, corte
front × back, o filtro do que vira registro, destino do não coberto**). Esta skill é a dona do despacho.

## 1. Restrição de capacidade — leia antes de sequenciar

Roteamento errado quase nunca é "escolhi o agente errado": é "pedi algo que ele não tem ferramenta
para fazer".

| Restrição | Consequência no plano |
|---|---|
| **Chefe despacha; apoio não despacha** | Todo chefe (lista em `references/despacho-de-dominio.md`) alcança **os outros chefes** — nunca o apoio deles direto —, todo o núcleo, a organização e os próprios apoios. **Nenhum chefe é ponto de entrada do ecossistema inteiro**, só do próprio domínio; precisando de domínio não instalado, **declara a lacuna e para**, nunca simula o time que falta. A `storm` aciona o `iron-man`, não os apoios dele. Apoio **não alcança ninguém**: devolve o resultado a quem o acionou. **Exceções nominais, e só elas:** `nightcrawler`, `cyclops` e `karen-page` → `silver-surfer`; `modok` → `howard-the-duck`; `stan-lee` → `legion`, `jack-kirby` e um agente genérico só para parecer. |
| **Só o chefe reporta custo e status** | Os dois reportes de fim de tarefa (ao `howard-the-duck` e ao `legion`) saem **do chefe**, nunca do apoio — evita duas sessões escrevendo o mesmo registro. `legion`, `howard-the-duck` e `stan-lee` não reportam custo; o consumo deles chega pelo `modok`. **Despachando o `legion`, o chefe manda o material inteiro, nunca o veredito** (ver `despacho-de-dominio.md`, "O filtro do que vira registro"). |
| **Boa parte não tem `Write`/`Edit`** | Esses devolvem análise no texto, artefato na ferramenta de design ou link. "Salva num `.md`" ou "corrige isso" trava neles. É desenho, não lacuna: **gate não escreve** (`silver-surfer`, `echo`; `living-tribunal` e `iron-man` só o diário da sessão) e **quem investiga entrega laudo** para outro aplicar (`jessica-jones` e os apoios de infra sem escrita). |
| **`Bash` é de parte deles** | Build, teste e script são desse grupo. `storm` e `howard-the-duck` não rodam comando — menor privilégio; por isso existe o `modok`. Os não técnicos com `Bash` (`phil-coulson`, `mephisto`, `madame-web`, `alicia-masters`) têm escopo estreito, escrito em `capacidades-por-agente.md`. |
| **Ter `Bash` na infra não é ter `Bash` igual** | Só `ant-man` (em `localhost`) e `war-machine` (`import` confirmado) mudam estado. Os outros leem, rodam `plan`/`validate`, ou não têm `Bash`. Pedir "aplica" a qualquer um trava, e é para travar. |
| **Guarda em hook recusa por código** | Se o ambiente tiver guarda: leitura de valor de segredo, `push`/`merge`/`rebase`, `--no-verify` e verbo de mutação de infra são **negados antes de executar**, para qualquer agente. Passo que dependa de um deles não roda — vira comando entregue à pessoa. |

## 2. Ordem entre skills — as quatro cujo erro não se desfaz

Todas as regras, com motivo: `references/ordem-entre-skills.md`. Estas ficam aqui porque inverter
qualquer uma custa retrabalho ou dano irreversível:

- **Telemetria:** plano (`cerebro`, **antes de existir código**) → **parecer da
  `invisible-woman`** → instrumentação. Instrumentar antes do parecer coleta dado pessoal que não
  se desfaz apagando código.
- **`living-tribunal` é o gate final** e exige critério de aceite para auditar: sem critério,
  acionar `cyclops` e/ou `nightcrawler` antes. `verification-before-completion` roda
  **antes** de qualquer "pronto"; code review é **insumo**, nunca veredito.
- **Design:** modo Base antes de Complementares e Feedbacks; organização do board só **depois** do
  desenho; AS-IS é `scarlet-witch` (captura) → `crystal` (organiza) → design.
- **Requisitos:** Gherkin é exclusivo do card do tracker de tarefas e **proibido** na especificação
  (`write-spec`) — precisando dos dois, duas invocações e dois artefatos.

## 3. Pipeline completo, e por que quase nunca se usa inteiro

`cyclops` → `nightcrawler` → `crystal` → `mister-fantastic` +
`scarlet-witch` (paralelos, se independentes) → `living-tribunal` → `howard-the-duck`.
Aciona-se o **mínimo que fecha a demanda**; `stan-lee` fica fora do pipeline.

**Granularidade obrigatória para código:** nunca delegar "a feature inteira" — uma chamada por
tela/componente (`scarlet-witch`) ou módulo/endpoint (`mister-fantastic`). É granularidade de
**chamada**, não de **PR** (`references/decisoes-de-desenho.md`).

## 4. Manutenção

Este mapa e a fronteira de cada chefe são duas metades da mesma informação — mudar uma exige
atualizar a outra no mesmo momento. Pré-carregada pelos chefes, que são quem despacha; o
`stan-lee` a mantém lendo o arquivo direto.
