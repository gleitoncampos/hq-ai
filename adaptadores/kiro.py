"""Adaptador Kiro (engine v3): `.kiro/agents/*.json` + `prompts/`, `.kiro/skills/` e `AGENTS.md`."""
import json
import shutil
from pathlib import Path

import esquema

FERRAMENTAS = {"leitura": "read", "escrita": "write", "shell": "shell", "rede": "web"}
AGENTS_MD = """# stanlee

Agentes em `.kiro/agents/`, skills próprias em `.kiro/skills/`. Quem despacha quem está em `ROTEAMENTO.md`: siga-o ao delegar.
Skills de terceiro em ~/.agents/skills/ (instale com npx skills add; ver README do StanLee).
"""


def agente_json(a, terceiros=frozenset()):
    tools = [FERRAMENTAS[c] for c in a.capacidades if c in FERRAMENTAS]
    tools += [f"subagent/{d}" for d in a.despacha]
    # O v3 ignora allowedTools e --trust-tools; sem terminal, todo `ask` vira negação.
    regras = [{"capability": "skill", "effect": "allow"}]
    if a.despacha:
        regras.append({"capability": "subagent", "match": list(a.despacha), "effect": "allow"})
    # Terceiro sob demanda não tem cópia em .kiro/skills/: sem resource, o agente não a acha.
    skills = dict.fromkeys([*a.skills, *(s for s in a.skills_sob_demanda if s in terceiros)])
    return {
        "name": a.nome,
        "description": a.descricao,
        "prompt": f"file://./prompts/{a.nome}.md",
        "tools": tools,
        "resources": [f"skill://{'~/.agents' if s in terceiros else '.kiro'}/skills/{s}/SKILL.md"
                      for s in skills],
        "permissions": {"rules": regras},
    }


def gerar(agentes, skills_dir, saida):
    destino = Path(saida) / ".kiro/agents"
    (destino / "prompts").mkdir(parents=True, exist_ok=True)
    terceiros = frozenset(esquema.dependencias(Path(skills_dir).parent))
    for a in agentes:
        (destino / "prompts" / f"{a.nome}.md").write_text(a.corpo, encoding="utf-8")
        (destino / f"{a.nome}.json").write_text(
            json.dumps(agente_json(a, terceiros), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for s in sorted(p.parent for p in Path(skills_dir).glob("*/SKILL.md")):
        shutil.copytree(s, Path(saida) / ".kiro/skills" / s.name, dirs_exist_ok=True)
    shutil.copy(Path(skills_dir).parent / "ROTEAMENTO.md", Path(saida) / "ROTEAMENTO.md")
    (Path(saida) / "AGENTS.md").write_text(AGENTS_MD, encoding="utf-8")
