# Claude Code

Status: testado em 2026-12-28 (Claude Code 2.1.358). Instalado pelo marketplace local em escopo de usuário: 19 agentes na lista, skill própria e sob demanda carregam, `iron-man` despacha `war-machine`, e o hook nega leitura de `.env`, `general-purpose` e alvo fora da topologia. Os smokes de `scripts/` usam `--plugin-dir` e foram medidos com as skills de terceiro ligadas como skills de projeto por symlink; à parte, uma sonda com `--setting-sources user` e `--plugin-dir` mostrou o preload `skills:` de um agente de plugin (`war-machine`) trazendo `terraform-skill` e `caveman` de `~/.claude/skills`.

1. Gerar: `python3 scripts/gerar.py --runtime claude --saida dist/claude`. Se faltar dependência, nada é gerado: rode os comandos `npx skills add` que ele listar e repita (ver "Dependências" no README).
2. Instalar o marketplace local (o Claude lê os plugins direto de `dist/claude`: não apague a pasta depois):
   `claude plugin marketplace add ./dist/claude`
   `claude plugin install stanlee-nucleo@stanlee` e depois cada `stanlee-<dominio>@stanlee` que quiser (todos dependem do `stanlee-nucleo`).
   Para testar sem instalar: `claude --plugin-dir dist/claude/stanlee-nucleo --plugin-dir dist/claude/stanlee-infra ...`
3. Verificar: `claude plugin validate dist/claude`; numa sessão, `/agents` lista `stanlee-<dominio>:<agente>`. Smoke completo: `scripts/smoke.sh claude /tmp/smoke && python3 scripts/smoke_avaliar.py /tmp/smoke`.

Mapeamento:
- capacidades → `tools`: leitura→`Read, Grep, Glob`; escrita→`Write, Edit`; shell→`Bash`; rede→`WebFetch, WebSearch`; despacho→`Agent(stanlee-<dom>:<alvo>)`; skills → `Skill` + `skills:` (preload); skills_sob_demanda → só `Skill`, sem preload.
- Agente com `conector:*`: sem `tools` (para herdar as ferramentas MCP) e com `disallowedTools` negando o que não foi declarado. `ListAgents` e `SendMessage` são sempre negados; `Agent` só é negado a quem não despacha. Quem despacha fica com `Agent` sem restrição de alvo no frontmatter: o único controle de despacho é o hook.
- `nivel` → `model`: rapido→haiku, medio→sonnet, forte→opus.
- Guardas (`guardas/*.mjs`) entram como hooks `PreToolUse` do `stanlee-nucleo`: segredo em `Read|Edit|Write|Grep|Bash`, despacho em `Agent|Task`. Requer `node` no PATH.
- Topologia: o adaptador grava `stanlee-nucleo/hooks/topologia.json` (agente → `despacha`) e a `guarda-despacho` nega a um agente stanlee qualquer alvo fora da lista dele, inclusive `general-purpose`, `Explore` e `Agent` sem `subagent_type`.
- ⚠️ Sem hooks ativos (ex.: política da organização que bloqueia hooks de plugin, ou `node` fora do PATH), as guardas falham abertas: não há bloqueio de segredo nem topologia, e os agentes com conector que despacham podem acionar `general-purpose` ou qualquer outro alvo.
- Conectores (design, tracker, navegador, observabilidade) são MCP que você conecta por conta própria; sem eles, o agente declara a lacuna.
