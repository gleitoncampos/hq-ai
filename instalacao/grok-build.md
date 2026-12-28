# Grok Build

Status: não testado

Grok Build se declara compatível com plugins do Claude Code e lê `AGENTS.md`/`CLAUDE.md`. Docs: https://docs.grok.com/build/features/skills-plugins-marketplaces , https://docs.grok.com/build/features/subagents , https://docs.grok.com/build/features/project-rules

Os dois caminhos usam a saída de `gerar.py --runtime claude`, que exige as dependências em `~/.claude/skills` (`npx skills add ... -a claude-code`).

Caminho 1 (plugins do Claude):
1. `python3 scripts/gerar.py --runtime claude --saida dist/claude`
2. `grok --plugin-dir dist/claude/stanlee-nucleo --plugin-dir dist/claude/stanlee-<dominio> ...`, ou copiar os plugins para `~/.grok/plugins/`.

Caminho 2 (sem plugin):
1. Skills: copiar `skills/*` (só as próprias) para `.grok/skills/` (ou `~/.grok/skills/`) e instalar as dependências com `npx skills add` (tabela em "Dependências" no README).
2. Agentes: copiar os `.md` gerados em `dist/claude/stanlee-*/agents/` para `.grok/agents/`. A doc não publica o formato do frontmatter de agente; o do Claude é o ponto de partida.
3. Copiar `ROTEAMENTO.md` e citar no `AGENTS.md` do projeto.

Verificar: `grok inspect` lista as regras carregadas; pedir a lista de agentes e acionar `iron-man`.

Lacunas: formato de agente e de manifesto não documentados; não se sabe se `tools`, `disallowedTools` e os hooks das guardas são respeitados.
