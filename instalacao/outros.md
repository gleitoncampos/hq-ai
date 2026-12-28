# Outros runtimes

Status: não testado

Qualquer runtime que siga o padrão Agent Skills (https://agentskills.io) e aceite instruções por arquivo:
1. Skills: copiar `skills/<skill>/` (só as próprias) para a pasta de skills do runtime (muitos leem `.agents/skills/`) e instalar as dependências com `npx skills add`, com o `-a` do seu runtime (ver `npx skills add --help`; tabela em "Dependências" no README).
2. Agentes: cada `agentes/<dominio>/<nome>.md` vira um agente/persona do runtime — `descricao` é o critério de roteamento, o corpo é o prompt de sistema, `skills` são as skills a carregar, `capacidades` dizem quais ferramentas liberar (leitura, escrita, shell, rede, despacho, conector:<tipo>), `despacha` diz quem ele pode acionar, `nivel` (rapido/medio/forte) sugere o tamanho do modelo.
3. Sem subagentes no runtime: use o agente como instrução de papel na sessão principal e siga `ROTEAMENTO.md` à mão.
4. Guardas: `guardas/*.mjs` leem o JSON de `PreToolUse` do Claude Code no stdin; adapte ao formato de hook do runtime, se houver. Sem hook, a regra fica só no texto.

Verificar: o runtime lista os agentes e carrega uma skill (ex.: `caveman`, que vem da instalação das dependências) quando pedido.
