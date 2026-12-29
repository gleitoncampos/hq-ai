# Ordem entre skills — regra, motivo e o que quebra ao inverter

O `SKILL.md` traz as duas ordens mais caras de inverter. Aqui ficam todas, com o *por quê* — útil quando
alguém quiser mudar a ordem e precisar saber o que ela protegia.

## Ciclo de desenvolvimento, na ordem

1. `brainstorming` (`iron-man` na infra; a sessão principal fora dela) — antes de qualquer construção. Trava a implementação até o
   design ser aprovado: curto em mudança pequena, completo em projeto.
2. `writing-plans` (idem) — depois do design aprovado.
3. `using-git-worktrees` (`mister-fantastic`/`scarlet-witch`) — na hora de executar, com baseline
   de teste limpo.
4. `test-driven-development` (`mister-fantastic`/`scarlet-witch`) — teste sempre antes do código.
5. `verification-before-completion` (quem entrega) — antes de qualquer alegação de pronto, e sempre
   antes de acionar o `living-tribunal`.
6. `requesting-code-review` (`iron-man`, só como roteiro da revisão final do branch na
   `subagent-driven-development`) — revisão é **insumo**, não veredito. Ordem:
   implementação → verificação → revisão (opcional) → **`living-tribunal`** → aval humano de merge.
7. `receiving-code-review` (`mister-fantastic`/`scarlet-witch`) — ao receber reprovação ou achado.
   Item ambíguo trava a implementação de **todos** os itens.
8. `finishing-a-development-branch` (`mister-fantastic`/`scarlet-witch`) — só com tudo verde.
   Merge/PR/manter é decisão humana, nunca do agente.

Fora da linha:

- `systematic-debugging` (`jessica-jones`) — acionada por defeito, em qualquer ponto. A fase de
  correção não é dela: o laudo descreve a correção e o teste que falha primeiro; quem aplica é o
  frontend ou o backend.
- `subagent-driven-development` (`iron-man` na infra; a sessão principal fora dela) — entre o
  plano aprovado e a implementação; os passos 4 e 5 acontecem dentro de cada tarefa.

## Dado pessoal novo

Campo, evento ou log com dado pessoal ou sensível: parecer do humano responsável por privacidade
**antes** de instrumentar. Inverter = instrumentar campo que ainda vai ser vetado; dado pessoal
coletado sem parecer não se desfaz apagando o código.

## Antes do `living-tribunal`

`auditoria-qa-interface` precisa de critério de aceite. Sem ele, peça critério e fluxo a quem trouxe
a demanda antes. Auditar sem critério vira opinião, e opinião não serve de gate: o implementador não
sabe o que corrigir.

## Fechamento de sessão

`medir-consumo` (`modok`) extrai → `registro-custo` (`howard-the-duck`) registra. Quem
mede nunca escreve o registro; quem registra nunca extrai o dado. A separação existe porque medir
exige `Bash`, e agente de registro não tem essa tool (`decisoes-de-desenho.md`).

## Manutenção do ecossistema

Decisão e gravação são do humano responsável; achado de agente vira reporte a ele. Criar ou remover
agente, ou mexer nas skills de alguém, obriga a atualizar na mesma passada a fronteira do chefe do
domínio, **esta skill** e a `protocolo-agentes`.
