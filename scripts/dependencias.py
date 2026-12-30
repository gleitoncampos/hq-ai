"""Skills de terceiro: presença e revisão na pasta global do runtime e comando de instalação."""
import hashlib
import os
import shlex
from pathlib import Path

PASTAS = {"claude": ".claude/skills", "codex": ".agents/skills", "kiro": ".agents/skills"}
AGENTE_NPX = {"claude": "claude-code", "codex": "codex", "kiro": "kiro-cli"}
IGNORADOS = {"metadata.json", ".git", "__pycache__"}


def usadas(agentes, deps):
    return sorted({s for a in agentes for s in (*a.skills, *a.skills_sob_demanda) if s in deps})


def faltantes(agentes, deps, runtime, home):
    pasta = Path(home) / PASTAS[runtime]
    return [s for s in usadas(agentes, deps) if not (pasta / s / "SKILL.md").is_file()]


def hash_pasta(pasta):
    """SHA-256 do conteúdo da skill; ignora o que não vem da fonte e symlink quebrado."""
    pasta, linhas = Path(pasta), []
    for raiz, dirs, arquivos in os.walk(pasta, followlinks=True):
        dirs[:] = [d for d in dirs if d not in IGNORADOS]
        for nome in arquivos:
            arq = Path(raiz) / nome
            if nome not in IGNORADOS and arq.is_file():
                linhas.append((arq.relative_to(pasta).as_posix(), hashlib.sha256(arq.read_bytes()).hexdigest()))
    return hashlib.sha256("".join(f"{c}\0{h}\n" for c, h in sorted(linhas)).encode()).hexdigest()


def divergentes(agentes, deps, runtime, home):
    """Skills usadas cuja cópia instalada difere da versão revisada (só as que têm sha256)."""
    pasta = Path(home) / PASTAS[runtime]
    return [s for s in usadas(agentes, deps) if "sha256" in deps[s] and hash_pasta(pasta / s) != deps[s]["sha256"]]


def comando(nome, dep, runtime):
    skill = shlex.quote(dep.get("skill", nome))
    repo = f"{dep['repo']}@{dep['commit']}" if "commit" in dep else dep["repo"]
    cmd = f"npx skills add {repo} --skill {skill} -g -a {AGENTE_NPX[runtime]} -y"
    return cmd + " --full-depth" if dep.get("full_depth") else cmd
