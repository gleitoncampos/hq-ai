# Convenção de skill — resumo portável

A regra curta está no `SKILL.md`. Este resumo serve quando a `writing-skills` não estiver
disponível — ela é a dona do detalhe completo e vence este arquivo onde divergirem.

## O mínimo que não pode faltar

- **O nome classifica a quem a skill serve:** agnóstica (roda fora do ecossistema, não cita agente
  nem pasta do ecossistema) ou específica do ecossistema. Use a convenção de prefixo/sufixo que o
  projeto adotar, e confira a família **antes** de escrever, não depois.
- **Regra que cite o ecossistema, uma pasta ou um agente nunca entra em skill agnóstica.** Vai no
  arquivo do agente, numa decisão de área ou numa skill específica.
- **Toda skill agnóstica carrega a trava de alteração** (modelo: o bloco no topo do `SKILL.md` desta
  skill) — ela roda fora do ecossistema, e a trava é o único mecanismo que sobrevive à saída.
- **Skill é sempre pasta** (`<nome>/SKILL.md` + `references/`), com **um artefato só** — nunca
  `.skill` e `.zip` da mesma skill coexistindo.
- **Teto duro do `SKILL.md`: 7.168 B.** Acima disso, justificativa, tabela, exemplo e caso real
  descem para `references/`; fica gatilho, regra e decisão. Exceção: regra pode morar no reference
  que o `SKILL.md` manda abrir nominalmente e sem alternativa — depois de descartar que sejam dois
  ofícios e de comprimir a redação.
- **`description` tem teto de 1024 bytes UTF-8, não caracteres** — agente e skill. Acento e `—`
  custam 2-3 B, e acima do teto o item é **ignorado sem erro**. Medir em bytes ao criar e ao
  alterar; alvo ≤ 975 B. Com `": "` no texto, precisa de aspas (armadilhas 8 e 9). Em skill, só
  gatilho ("Use quando…"), sem dizer o que ela faz, fechando com a exclusão ("NÃO use para…") que
  nomeia quem cobre o caso, quando existir. Skill existente migra quando uma mudança a toca; skill
  não tocada não é achado, e fork de terceiro é isento. Em agente, três partes.
- **Skill de terceiro nunca se edita, mesmo quebrada** — só perde acesso (sai do `skills:` do
  agente), nunca se conserta nem se contorna com hook ou subagente.
- **Pasta de skill nunca carrega segredo** (`.env`, token, chave, credencial) — ela é feita para ser
  copiada, e o segredo vaza junto. Conferir antes de empacotar.
