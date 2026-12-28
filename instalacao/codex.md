# Codex CLI

Status: não testado (smoke pendente — ver "Smoke")

1. Gerar: `python3 scripts/gerar.py --runtime codex --saida dist/codex`. Se faltar dependência, nada é gerado: rode os comandos `npx skills add` que ele listar e repita (ver "Dependências" no README).
2. Copiar para o projeto. ⚠️ Não use `cp -r dist/codex/. <projeto>/`: sobrescreve o `AGENTS.md` e o `.codex/config.toml` que o projeto já tem. Copie só o que é novo e faça merge à mão no resto:
   - `cp -r dist/codex/.codex/agents <projeto>/.codex/ && cp -r dist/codex/.agents/skills <projeto>/.agents/ && cp dist/codex/ROTEAMENTO.md <projeto>/` (crie `<projeto>/.codex` e `<projeto>/.agents` antes, se não existirem);
   - `AGENTS.md`: acrescente a linha `Agentes em .codex/agents/, skills em .agents/skills/. Quem despacha quem está em ROTEAMENTO.md: siga-o ao delegar.`;
   - `.codex/config.toml`: acrescente o bloco `[agents]` com `max_depth = 3` (se a seção já existir, só ajuste a chave).

   Para uso global: `.codex/agents` → `~/.codex/agents`, `.agents/skills` → `~/.agents/skills`.
3. O Codex só lê `.codex/` de projeto confiável: abra o projeto no `codex` e aceite a confiança (ou `codex exec --trust`, que grava a entrada em `~/.codex/config.toml`).
4. Verificar: pedir "liste os agentes personalizados" e acionar `iron-man` despachando `war-machine`.

Mapeamento: `nivel` → `model_reasoning_effort` (low/medium/high); `sandbox_mode` = `read-only` sem escrita nem shell, senão `workspace-write`; `[agents] max_depth = 3` para despacho aninhado. Doc: https://developers.openai.com/codex/subagents

Lacunas:
- **Sem guardas.** Não há equivalente aos hooks `PreToolUse` das guardas de segredo e de despacho no adaptador. A trava de `stan-lee` e `jack-kirby` vale só pela regra escrita nos agentes, e a leitura de `.env`/`*.pem` depende do sandbox e da sua aprovação.
- `despacha` não restringe quem o agente aciona; o Codex não tem lista de alvos por agente. `ROTEAMENTO.md` é a regra.
- A skill `medir-consumo` lê transcripts do Claude e não funciona no Codex.
- Skills globais em `~/.agents/skills` também aparecem para os agentes do projeto.

Smoke: `scripts/smoke.sh codex /tmp/smoke` precisa de projeto confiável e de um modelo disponível na sua conta.
