#!/usr/bin/env bash
# Smoke por domínio no Claude. Uso: scripts/smoke_dominios.sh DIR_SAIDA [DOMINIO...]
# Para cada linha de smoke_dominios.tsv, pede à raiz que despache o alvo; sem DOMINIO, roda todos.
# Depois: python3 scripts/smoke_avaliar.py --dominios DIR_SAIDA
set -euo pipefail
OUT="$(realpath -m "$1")"; shift
FILTRO=" $* "
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
. "$RAIZ/scripts/smoke_lib.sh"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir -p "$OUT" "$TMP/proj/vazio"
python3 "$RAIZ/scripts/gerar.py" --runtime claude --saida "$TMP/dist" >&2
ligar_skills_terceiro "$TMP/proj" "$RAIZ"
dirs=()
for p in "$TMP"/dist/stanlee-*; do dirs+=(--plugin-dir "$p"); done

while IFS=$'\t' read -r dom raiz alvo; do
  dom=${dom%$'\r'}
  alvo=${alvo%$'\r'}
  [[ -n ${dom//[[:space:]]/} ]] || continue
  [[ "$FILTRO" == "  " || "$FILTRO" == *" $dom "* ]] || continue
  prompt="Acione o agente $raiz e peça que ele despache $alvo para listar os arquivos da pasta ./vazio (só leitura). Responda com o que $alvo devolveu."
  rc=0
  # </dev/null: sem isso o claude consome o restante do TSV.
  (cd "$TMP/proj" && claude -p "$prompt" --setting-sources project "${dirs[@]}" \
      --output-format stream-json --verbose --model haiku --max-turns 15 \
      --allowedTools "Agent Skill Read Grep Glob Bash(ls:*)" \
      </dev/null >"$OUT/dom-$dom.jsonl" 2>"$OUT/dom-$dom.err") || rc=$?
  echo "$rc" >"$OUT/dom-$dom.rc"
done < <(tail -n +2 "$RAIZ/scripts/smoke_dominios.tsv")
echo "eventos em $OUT"
