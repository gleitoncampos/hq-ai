"""Adaptador Claude Code: marketplace `stanlee` com um plugin `stanlee-<dominio>` por domínio."""
import json
import re
import shutil
from collections import defaultdict
from pathlib import Path

FERRAMENTAS = {
    "leitura": ["Read", "Grep", "Glob"],
    "escrita": ["Write", "Edit"],
    "shell": ["Bash"],
    "rede": ["WebFetch", "WebSearch"],
}
MODELOS = {"rapido": "haiku", "medio": "sonnet", "forte": "opus"}
NUCLEO = "stanlee-nucleo"
GANCHOS = [("Read|Edit|Write|Grep|Bash", "guarda-segredo.mjs"), ("Agent|Task", "guarda-despacho.mjs")]


def _hooks():
    return {"PreToolUse": [
        {"matcher": m, "hooks": [{"type": "command", "timeout": 10,
                                  "command": f'node "${{CLAUDE_PLUGIN_ROOT}}/hooks/{g}"'}]}
        for m, g in GANCHOS]}


def plugin(dominio):
    return f"stanlee-{dominio}"


def _alvo(nome, dominios):
    return f"Agent({plugin(dominios[nome])}:{nome})" if nome in dominios else f"Agent({nome})"


def agente_md(a, dominios):
    """dominios: nome do agente → domínio, para qualificar os alvos de despacho."""
    fm = [f"name: {a.nome}", f"description: {json.dumps(a.descricao, ensure_ascii=False)}"]
    declaradas = [t for c in a.capacidades for t in FERRAMENTAS.get(c, [])]
    if "despacho" in a.capacidades:
        declaradas += [_alvo(d, dominios) for d in a.despacha]
    if a.skills or a.skills_sob_demanda:
        declaradas.append("Skill")
    if any(c.startswith("conector:") for c in a.capacidades):
        negadas = [t for ts in FERRAMENTAS.values() for t in ts if t not in declaradas]
        # `Agent(x)` aqui removeria a ferramenta Agent inteira: a topologia fica na guarda-despacho.
        if "despacho" not in a.capacidades:
            negadas.append("Agent")
        negadas += ["ListAgents", "SendMessage"]
        fm.append(f"disallowedTools: {', '.join(negadas)}")
    else:
        fm.append(f"tools: {', '.join(declaradas)}")
    fm.append(f"model: {MODELOS[a.nivel]}")
    if a.skills:
        fm.append(f"skills: {', '.join(a.skills)}")
    corpo = a.corpo
    if "despacho" in a.capacidades and a.nome in a.despacha:
        # O nome sem prefixo falha no Claude Code ("Agent type '<nome>' not found").
        corpo += (f"\n## Id da instância de si no Claude Code\n"
                  f"Despache a instância nova de você com `subagent_type: \"{plugin(dominios[a.nome])}:{a.nome}\"`; "
                  f"o nome sem o prefixo do plugin falha.\n")
    return "---\n" + "\n".join(fm) + "\n---\n" + corpo


def _dono_da_skill(agentes, textos=None):
    """textos: nome da skill → texto onde se procura citação (ver `_textos`)."""
    usos = defaultdict(set)
    for a in agentes:
        for s in a.skills + a.skills_sob_demanda:
            usos[s].add(a.dominio)
    dono = {s: (next(iter(d)) if len(d) == 1 else "nucleo") for s, d in usos.items()}
    # O nucleo não pode depender de outro plugin: skill citada por skill dele sobe junto (ponto fixo).
    textos = textos or {}
    fila = [s for s in textos if dono.get(s, "nucleo") == "nucleo"]
    while fila:
        texto = textos.get(fila.pop(), "")
        for s, d in dono.items():
            if d != "nucleo" and re.search(rf"(?<![a-z0-9-]){re.escape(s)}(?![a-z0-9-])", texto):
                dono[s] = "nucleo"
                fila.append(s)
    return dono


def _textos(skills_dir):
    """Nome da skill → SKILL.md mais as skills citadas explicitamente nos `.md` auxiliares."""
    pastas = {p.parent.name: p.parent for p in Path(skills_dir).glob("*/SKILL.md")}
    textos = {}
    for nome, pasta in pastas.items():
        raiz = pasta / "SKILL.md"
        partes = [raiz.read_text(encoding="utf-8")]
        for p in pasta.rglob("*.md"):
            if p != raiz:
                # Menção solta não conta em auxiliar (cascateava dezenas de skills): só `../../x/` e `superpowers:x`.
                citadas = re.findall(r"\.\./\.\./([a-z0-9-]+)/|superpowers:([a-z0-9-]+)", p.read_text(encoding="utf-8"))
                partes += [s for par in citadas for s in par if s in pastas]
        textos[nome] = "\n".join(partes)
    return textos


def gerar(agentes, skills_dir, saida):
    saida = Path(saida)
    dominios = {a.nome: a.dominio for a in agentes}
    dono = _dono_da_skill(agentes, _textos(skills_dir))
    for a in agentes:
        destino = saida / plugin(a.dominio) / "agents" / f"{a.nome}.md"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(agente_md(a, dominios), encoding="utf-8")
    for s in sorted(p.parent for p in Path(skills_dir).glob("*/SKILL.md")):
        shutil.copytree(s, saida / plugin(dono.get(s.name, "nucleo")) / "skills" / s.name, dirs_exist_ok=True)
    plugins = []
    for dom in sorted(set(dominios.values())):
        meta = {"name": plugin(dom), "version": "0.1.0",
                "description": f"Agentes do domínio {dom} do ecossistema stanlee.", "license": "MIT",
                "author": {"name": "stanlee"}}
        if plugin(dom) != NUCLEO:
            meta["dependencies"] = [NUCLEO]
        else:
            meta["hooks"] = _hooks()
            destino = saida / NUCLEO / "hooks"
            destino.mkdir(parents=True, exist_ok=True)
            for _, g in GANCHOS:
                shutil.copy(Path(skills_dir).parent / "guardas" / g, destino / g)
            (destino / "topologia.json").write_text(
                json.dumps({a.nome: a.despacha for a in agentes}, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8")
        p = saida / plugin(dom) / ".claude-plugin" / "plugin.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        plugins.append({"name": plugin(dom), "source": f"./{plugin(dom)}", "description": meta["description"]})
    m = saida / ".claude-plugin" / "marketplace.json"
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(json.dumps({"name": "stanlee", "description": "Agentes e skills do ecossistema stanlee.",
                             "owner": {"name": "stanlee"}, "plugins": plugins},
                            ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
