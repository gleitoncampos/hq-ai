# Ordem entre skills — regra, motivo e o que quebra ao inverter

O `SKILL.md` traz as quatro ordens irreversíveis. Aqui ficam todas, com o *por quê* — útil quando
alguém quiser mudar a ordem e precisar saber o que ela protegia.

## Ciclo de desenvolvimento, na ordem

1. `brainstorming` (`storm`) — antes de qualquer construção. Trava a implementação até o
   design ser aprovado: curto em mudança pequena, completo em projeto.
2. `writing-plans` (`storm`) — depois do design aprovado.
3. `using-git-worktrees` (`mister-fantastic`/`scarlet-witch`) — na hora de executar, com baseline
   de teste limpo.
4. `test-driven-development` (`mister-fantastic`/`scarlet-witch`) — teste sempre antes do código.
5. `verification-before-completion` (quem entrega) — antes de qualquer alegação de pronto, e sempre
   antes de acionar o `living-tribunal`.
6. `requesting-code-review` (só `storm`) — revisão é **insumo**, não veredito. Ordem:
   implementação → verificação → revisão (opcional) → **`living-tribunal`** → aval humano de merge.
7. `receiving-code-review` (`mister-fantastic`/`scarlet-witch`) — ao receber reprovação ou achado.
   Item ambíguo trava a implementação de **todos** os itens.
8. `finishing-a-development-branch` (`mister-fantastic`/`scarlet-witch`) — só com tudo verde.
   Merge/PR/manter é decisão humana, nunca do agente.

Fora da linha:

- `systematic-debugging` (`jessica-jones`) — acionada por defeito, em qualquer ponto. A fase de
  correção não é dela: o laudo descreve a correção e o teste que falha primeiro; quem aplica é o
  frontend ou o backend.
- `dispatching-parallel-agents` (só `storm`) — decide se 2+ frentes independentes abrem em
  paralelo ou em série.
- `subagent-driven-development` (`iron-man` na infra; a sessão principal fora dela) — entre o
  plano aprovado e a implementação; os passos 4 e 5 acontecem dentro de cada tarefa.

## Telemetria — a ordem que separa dois agentes que parecem um só

1. `plano-tracking` **modo plano** (`cerebro`) — desenha o plano
   **antes de existir código** e classifica cada propriedade como `sem dado pessoal` / `pessoal` /
   `sensível`.
2. `privacidade-dados` (`invisible-woman`) — só as propriedades pessoal/sensível. **Enquanto o
   parecer não voltar, a instrumentação delas fica bloqueada.** Entrega veredito por campo com
   alternativa técnica.
3. **Modo instrumentação** (`cerebro`) — implementa o aprovado, no frontend. Evento de
   camada back vai ao `mister-fantastic`, com nome, propriedade, trigger e critério de aceite.

Inverter = instrumentar campo que ainda vai ser vetado; dado pessoal coletado sem parecer não se
desfaz apagando o código.

## Design (`crystal`)

- `entregavel-figma` **modo Base** primeiro — cria a tela/componente.
- **Complementares** (dark mode + breakpoints) e **Feedbacks** (erro/sucesso/vazio/loading) só
  depois da base existir: derivam dela, não a inventam.
- **Organização espacial do board** vem depois de qualquer modo de desenho, nunca dentro da skill de
  desenho — misturar faz o layout do board contaminar o layout da tela.
- `design-critique` roda **antes** de finalizar e não é entrega. No fim, crítica vira retrabalho.
- **Conferir o handoff não é etapa do design**: quem desenha não audita a própria entrega. O gate é
  do `silver-surfer` (`design-handoff`, `revisao-pre-implementacao`), contra a skill de
  origem declarada.

## AS-IS antes de redesenhar

1. `documentacao-visual-as-is` (`scarlet-witch` — precisa de `Bash` para rodar o sistema local e
   capturar).
2. `organizacao-pre-design` (`crystal` — organiza as capturas).
3. Só então o design em cima do material.

Inverter = organizar screenshot que ainda não existe.

## Requisitos (`cyclops`)

- `write-spec` usa formato **condensado** (`condição → resultado`).
- Gherkin (Cenário/Dado/Quando/Então) é só do card do tracker de tarefas e **proibido** dentro da
  especificação. Precisando dos dois, duas invocações e dois artefatos.
- Card que ele **escreve** e card que **já existe** e ele analisa são trabalhos distintos: triagem
  não redige card; redação não aplica régua de recorrência.

Misturar os dois formatos já produziu documento 5× maior que o necessário.

## Antes do `living-tribunal`

`auditoria-qa-interface` precisa de critério de aceite. Sem ele, acionar `cyclops`
(critério) e/ou `nightcrawler` (fluxo) antes. Auditar sem critério vira opinião, e opinião não
serve de gate: o implementador não sabe o que corrigir.

## Antes do projeto começar

`mapeamento-dependencias` (`amadeus-cho`) é decisão de **escopo**: roda antes de definir o
que entra. Depois que a implementação começou, o mapa só descreve o feito.

## Fechamento de sessão

`medir-consumo` (`modok`) extrai → `registro-custo` (`howard-the-duck`) registra. Quem
mede nunca escreve o registro; quem registra nunca extrai o dado. A separação existe porque medir
exige `Bash`, e agente de registro não tem essa tool (`decisoes-de-desenho.md`).

## Antes da `betty-brant`

- Ela só publica arquivo que **já existe**, depois de `scarlet-witch` (código) ou `alicia-masters`
  (HTML de uso geral) — nunca antes, nunca no lugar delas.
- O artefato de design não passa por ela: a `crystal` publica sozinha.
- "Ajusta enquanto publica" é roteamento errado: correção volta a quem produziu; republicar é etapa
  separada.
- Quem monta o conteúdo aplica a identidade visual antes. A publicação confere de novo, mas **não
  corrige**: faltando algo, reporta em vez de publicar incompleto.

## Documentação de produto (`madame-web`)

Ordem de fontes: o catálogo decide se a capacidade existe e em que condição → o manual de uso
ensina como se faz na tela → a fonte técnica detalha o comportamento real do que já consta nos dois,
sem criar capacidade. Divergindo, o catálogo vence na afirmação e a divergência é reportada com as
duas citações.

## Manutenção do ecossistema (`stan-lee`) — ordem que protege a governança

1. **Decisão humana primeiro.** Materializa decisão já tomada; não decide escopo nem se um agente
   novo deve existir. Achado de outro agente vira reporte ao humano responsável, que aciona.
2. **Proposta antes de gravar**, sempre — mostrando o que sai, não só o que entra.
3. **Propagação na mesma passada.** Criar/remover agente ou mexer nas skills de alguém obriga a
   atualizar junto: a fronteira do chefe do domínio, **esta skill** e as contagens na
   `protocolo-agentes`.
4. Medir o tamanho da description antes de reempacotar uma skill, não depois.
