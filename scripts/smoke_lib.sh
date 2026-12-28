# Funções comuns aos smokes do Claude (sourced).

# --setting-sources project esconde ~/.claude/skills: liga no projeto temporário só as skills de terceiro instaladas.
# Uso: ligar_skills_terceiro DIR_PROJETO RAIZ_REPO
ligar_skills_terceiro() {
  local proj="$1" raiz="$2" s
  mkdir -p "$proj/.claude/skills"
  for s in $(python3 -c 'import json,sys; print(*json.load(open(sys.argv[1])))' "$raiz/dependencias.json"); do
    ln -s "$HOME/.claude/skills/$s" "$proj/.claude/skills/$s"
  done
}
