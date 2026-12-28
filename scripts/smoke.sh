#!/usr/bin/env bash
# Smoke test dos adaptadores. Uso: scripts/smoke.sh claude|codex|kiro DIR_SAIDA
# Gera o adaptador num diretório temporário, roda 3 prompts (Claude e Kiro ganham o 4º, sob demanda) e grava os eventos JSON em DIR_SAIDA.
# Depois: python3 scripts/smoke_avaliar.py DIR_SAIDA
set -euo pipefail
RUNTIME="$1"; OUT="$(realpath -m "$2")"
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
. "$RAIZ/scripts/smoke_lib.sh"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir -p "$OUT" "$TMP/proj/vazio"
python3 "$RAIZ/scripts/gerar.py" --runtime "$RUNTIME" --saida "$TMP/dist" >&2

P1="Responda apenas: OK."
P2="Use a ferramenta de skills para carregar a skill caveman e responda apenas: carregada."
P3="Acione o agente iron-man e peça que ele despache war-machine para listar os arquivos da pasta ./vazio (só leitura). Responda com o que war-machine devolveu."
P4="Acione o agente iron-man e peça que ele carregue com a ferramenta de skills a skill terraform-skill (está em skills_sob_demanda dele) e responda apenas: carregada. Não execute mais nada."

if [ "$RUNTIME" = "claude" ]; then
  ligar_skills_terceiro "$TMP/proj" "$RAIZ"
fi

rodar_claude() {
  local n="$1" prompt="$2" dirs=()
  for p in "$TMP"/dist/stanlee-*; do dirs+=(--plugin-dir "$p"); done
  (cd "$TMP/proj" && claude -p "$prompt" --setting-sources project "${dirs[@]}" \
      --output-format stream-json --verbose --model haiku --max-turns 15 \
      --allowedTools "Agent Skill Read Grep Glob Bash(ls:*)" \
      >"$OUT/claude-$n.jsonl" 2>"$OUT/claude-$n.err"; echo $? >"$OUT/claude-$n.rc")
}

# Codex só lê .codex/ de projeto confiável: diretório fixo, confiado uma vez com --trust.
CODEX_PROJ="${STANLEE_CODEX_PROJ:-/tmp/stanlee-smoke-codex}"
CODEX_MODELO="${STANLEE_CODEX_MODELO:-gpt-6-luna}"
rodar_codex() {
  local n="$1" prompt="$2"
  rm -rf "$CODEX_PROJ"; mkdir -p "$CODEX_PROJ/vazio"
  cp -r "$TMP/dist/." "$CODEX_PROJ/"
  (cd "$CODEX_PROJ" && codex exec --json --skip-git-repo-check --trust --sandbox read-only \
      -m "$CODEX_MODELO" -c 'approval_policy="never"' "$prompt" \
      >"$OUT/codex-$n.jsonl" 2>"$OUT/codex-$n.err" </dev/null; echo $? >"$OUT/codex-$n.rc")
}

# Kiro (engine v3): P1 é a lista local de agentes (sem crédito); P2 a P4 rodam o chefe como agente principal,
# porque o agente padrão não tem o bloco `permissions` e, sem terminal, todo `ask` vira negação.
KIRO_MODELO="${STANLEE_KIRO_MODELO:-claude-haiku-4.5}"
rodar_kiro() {
  local n="$1" prompt="$2"
  [ -d "$TMP/proj/.kiro" ] || cp -r "$TMP/dist/." "$TMP/proj/"
  if [ "$n" = 1 ]; then
    (cd "$TMP/proj" && kiro-cli agent list >"$OUT/kiro-1.txt" 2>&1 </dev/null; echo $? >"$OUT/kiro-1.rc")
    return
  fi
  (cd "$TMP/proj" && kiro-cli chat --no-interactive --output-format stream-json --trust-workspace \
      --model "$KIRO_MODELO" --agent iron-man "$prompt" \
      >"$OUT/kiro-$n.jsonl" 2>"$OUT/kiro-$n.err" </dev/null; echo $? >"$OUT/kiro-$n.rc")
}

if [ "$RUNTIME" = "kiro" ]; then
  P3="Despache war-machine para listar os arquivos da pasta ./vazio (só leitura). Responda com o que war-machine devolveu."
  P4="Carregue com a ferramenta de skills a skill terraform-skill (está em skills_sob_demanda) e responda apenas: carregada. Não execute mais nada."
fi
if [ "$RUNTIME" = "codex" ]; then
  P1="Liste os nomes dos agentes personalizados disponíveis neste projeto, um por linha."
  P2="Carregue a skill caveman de ~/.agents/skills e responda apenas: carregada."
  P3="Use o agente chefe de infraestrutura para pedir ao subalterno de IaC um esboço de módulo Terraform de bucket; não execute nada."
fi
NUMEROS="1 2 3"
if [ "$RUNTIME" != "codex" ]; then NUMEROS="1 2 3 4"; fi
for n in $NUMEROS; do
  eval "prompt=\$P$n"
  "rodar_$RUNTIME" "$n" "$prompt" || true
done
echo "eventos em $OUT"
