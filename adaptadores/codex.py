"""Adaptador Codex: `.codex/agents/*.toml`, `.agents/skills/` e `AGENTS.md`."""
import json
import shutil
from pathlib import Path

ESFORCO = {"rapido": "low", "medio": "medium", "forte": "high"}
AGENTS_MD = """# stanlee

Agentes em `.codex/agents/`, skills em `.agents/skills/`. Quem despacha quem está em `ROTEAMENTO.md`: siga-o ao delegar.
"""


def _str(v):
    # JSON string escapada é string básica TOML válida para o texto destes campos.
    return json.dumps(v, ensure_ascii=False)


def agente_toml(a):
    muda = "escrita" in a.capacidades or "shell" in a.capacidades
    linhas = [
        f"name = {_str(a.nome)}",
        f"description = {_str(a.descricao)}",
        f"model_reasoning_effort = {_str(ESFORCO[a.nivel])}",
        f"sandbox_mode = {_str('workspace-write' if muda else 'read-only')}",
        f"developer_instructions = {_str(a.corpo)}",
    ]
    return "\n".join(linhas) + "\n"


def gerar(agentes, skills_dir, saida):
    saida = Path(saida)
    (saida / ".codex/agents").mkdir(parents=True, exist_ok=True)
    for a in agentes:
        (saida / ".codex/agents" / f"{a.nome}.toml").write_text(agente_toml(a), encoding="utf-8")
    (saida / ".codex/config.toml").write_text("[agents]\nmax_depth = 3\n", encoding="utf-8")
    for s in sorted(p.parent for p in Path(skills_dir).glob("*/SKILL.md")):
        shutil.copytree(s, saida / ".agents/skills" / s.name, dirs_exist_ok=True)
    raiz = Path(skills_dir).parent
    shutil.copy(raiz / "ROTEAMENTO.md", saida / "ROTEAMENTO.md")
    (saida / "AGENTS.md").write_text(AGENTS_MD, encoding="utf-8")
