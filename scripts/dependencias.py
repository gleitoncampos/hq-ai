"""Skills de terceiro: presença na pasta global do runtime e comando de instalação."""
import shlex
from pathlib import Path

PASTAS = {"claude": ".claude/skills", "codex": ".agents/skills", "kiro": ".agents/skills"}
AGENTE_NPX = {"claude": "claude-code", "codex": "codex", "kiro": "kiro-cli"}


def usadas(agentes, deps):
    return sorted({s for a in agentes for s in (*a.skills, *a.skills_sob_demanda) if s in deps})


def faltantes(agentes, deps, runtime, home):
    pasta = Path(home) / PASTAS[runtime]
    return [s for s in usadas(agentes, deps) if not (pasta / s / "SKILL.md").is_file()]


def comando(nome, dep, runtime):
    skill = shlex.quote(dep.get("skill", nome))
    cmd = f"npx skills add {dep['repo']} --skill {skill} -g -a {AGENTE_NPX[runtime]} -y"
    return cmd + " --full-depth" if dep.get("full_depth") else cmd
