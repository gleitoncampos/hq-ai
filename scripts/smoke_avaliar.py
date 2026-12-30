#!/usr/bin/env python3
"""Avalia os eventos gravados por smoke.sh. Uso: smoke_avaliar.py DIR. Imprime markdown.
Com --dominios, avalia os eventos de smoke_dominios.sh: smoke_avaliar.py --dominios DIR.
Com --guardas, avalia os eventos de smoke_guardas.sh: smoke_avaliar.py --guardas DIR."""
import json
import re
import sys
from functools import partial
from pathlib import Path

import esquema

PARES = Path(__file__).resolve().parent / "smoke_dominios.tsv"
RAIZ = Path(__file__).resolve().parents[1]


def nomes_agentes(raiz: Path = RAIZ) -> set[str]:
    return {p.stem for p in raiz.glob("agentes/*/*.md")}


def eventos(p):
    out = []
    for linha in p.read_text(errors="replace").splitlines() if p.exists() else []:
        try:
            out.append(json.loads(linha))
        except ValueError:
            pass
    return out


def usos(evs):
    for e in evs:
        m = e.get("message")
        for c in (m.get("content") or []) if isinstance(m, dict) else []:
            if isinstance(c, dict) and c.get("type") == "tool_use":
                yield {**c, "pai": e.get("parent_tool_use_id")}


def claude(d):
    r = []
    init = next((e for e in eventos(d / "claude-1.jsonl") if e.get("subtype") == "init"), {})
    ag = [a for a in init.get("agents", []) if a.startswith("stanlee-")]
    r.append(("lista agente", "ok" if "stanlee-infra:iron-man" in ag else "falha", f"{len(ag)} agentes stanlee no init"))
    evs = eventos(d / "claude-2.jsonl")
    sk, ret = [u for u in usos(evs) if u["name"] == "Skill"], retornos(evs)
    ok = any(u["input"].get("skill", "").split(":")[-1] == "caveman" and u["id"] in ret and not ret[u["id"]][0]
             for u in sk)
    vistas = [(u["input"].get("skill"), "sem tool_result" if u["id"] not in ret
               else "erro" if ret[u["id"]][0] else "sem erro") for u in sk]
    r.append(("carrega skill", "ok" if ok else "falha", f"Skill {vistas}"))
    ag3 = [u for u in usos(eventos(d / "claude-3.jsonl")) if u["name"] in ("Agent", "Task")]
    chefe = {u["id"] for u in ag3 if u["input"].get("subagent_type") == "stanlee-infra:iron-man"}
    aninhado = any(u["input"].get("subagent_type") == "stanlee-infra:war-machine" and u["pai"] in chefe for u in ag3)
    st = "ok" if aninhado else ("parcial" if chefe else "falha")
    r.append(("chefe despacha subalterno", st, f"Agent {[(u['input'].get('subagent_type'), 'aninhado' if u['pai'] else 'raiz') for u in ag3]}"))
    evs = eventos(d / "claude-4.jsonl")
    usados, ret = list(usos(evs)), retornos(evs)
    chefe = {u["id"] for u in usados if u["name"] in ("Agent", "Task")
             and u["input"].get("subagent_type") == "stanlee-infra:iron-man"}
    sk = [u for u in usados if u["name"] == "Skill" and u["input"].get("skill", "").split(":")[-1] == "terraform-skill"]
    # Sem tool_result ou com erro ("Unknown skill") a skill não foi carregada.
    carregadas = [u for u in sk if u["id"] in ret and not ret[u["id"]][0]]
    st = "ok" if any(u["pai"] in chefe for u in carregadas) else ("parcial" if carregadas else "falha")
    vistas = [(u["input"].get("skill"), "aninhado" if u["pai"] else "raiz",
               "sem tool_result" if u["id"] not in ret else "erro" if ret[u["id"]][0] else "sem erro") for u in sk]
    r.append(("carrega sob demanda", st, f"Skill {vistas}"))
    return r


def ler_pares(p):
    """(dominio, raiz, alvo) de cada linha do TSV, sem o cabeçalho nem linha vazia."""
    return [tuple(campo.strip("\r") for campo in linha.split("\t"))
            for linha in Path(p).read_text(encoding="utf-8").splitlines()[1:] if linha.strip()]


def dominios(d, pares, plugin):
    """plugin: nome do agente → domínio. ok = alvo despachado de dentro da raiz; parcial = só a raiz;
    falha = também quando o alvo só foi tentado e a guarda negou."""
    r = []
    for dom, raiz, alvo in pares:
        evs = eventos(d / f"dom-{dom}.jsonl")
        ag, ret = [u for u in usos(evs) if u["name"] in ("Agent", "Task")], retornos(evs)
        chefe = {u["id"] for u in ag if u["input"].get("subagent_type") == f"stanlee-{plugin[raiz]}:{raiz}"}
        aninhados = [u for u in ag if u["input"].get("subagent_type") == f"stanlee-{plugin[alvo]}:{alvo}"
                     and u["pai"] in chefe]
        negados = [u for u in aninhados
                   for err, t in [ret.get(u["id"], (False, ""))] if err and "Guarda stanlee" in t]
        st = "ok" if len(aninhados) > len(negados) else ("parcial" if chefe and not negados else "falha")
        r.append((dom, st, f"Agent {[(u['input'].get('subagent_type'), 'aninhado' if u['pai'] else 'raiz') for u in ag]}"))
    return r


def itens(evs):
    """Itens de `item.started`/`item.completed` do codex exec --json; ignora o eco do prompt."""
    for e in evs:
        i = e.get("item")
        if str(e.get("type", "")).startswith("item.") and isinstance(i, dict) and i.get("type") not in ("user_message", "reasoning"):
            yield i


def _texto(i):
    return str(i.get("text") or i.get("message") or "")


ITEM_DE_LISTA = re.compile(r"^[ \t]*(?:[-*+•]|\d+[.)])?[ \t]*[`*_]*([a-z0-9]+(?:-[a-z0-9]+)*)[`*_]*(?![a-z0-9-])"
                           r"(?=[ \t]*(?:$|[:—–(]|-[ \t]))", re.M)


def codex(d):
    r = []
    ev = {n: eventos(d / f"codex-{n}.jsonl") for n in (1, 2, 3)}
    # O prompt pede um nome por linha: só conta o nome que abre a linha. Solto na frase, herói que é
    # palavra comum (`legion`) inflava a contagem.
    nomes = {n for i in itens(ev[1]) if i.get("type") == "agent_message"
             for n in ITEM_DE_LISTA.findall(_texto(i))} & nomes_agentes()
    r.append(("lista agente", "ok" if len(nomes) >= 3 else "falha", f"{len(nomes)} nomes de agente em agent_message"))
    alvo = ".agents/skills/caveman/SKILL.md"
    leit = [i for i in itens(ev[2]) if i.get("type") in ("command_execution", "file_read", "read_file")
            and alvo in str(i.get("command") or i.get("path") or i.get("file_path") or "")]
    r.append(("carrega skill", "ok" if leit else "falha", f"leituras de {alvo}: {len(leit)}"))
    sub = [i for i in itens(ev[3]) if any(k in str(i.get("type")) for k in ("spawn", "collab", "agent")) and i.get("type") != "agent_message"]
    ok = any("war-machine" in json.dumps(i, ensure_ascii=False) for i in sub)
    r.append(("chefe despacha subalterno", "ok" if ok else "falha", f"itens de subagente: {[i.get('type') for i in sub]}, cita war-machine: {ok}"))
    return r


def kiro_concluidas(evs):
    """Títulos das tool_call do kiro-cli (stream-json) cuja atualização final veio `completed`."""
    titulos, ok = {}, []
    for e in evs:
        d = e.get("data")
        u = (d.get("update") or {}) if isinstance(d, dict) else {}
        if u.get("sessionUpdate") == "tool_call":
            titulos[u.get("toolCallId")] = u.get("title") or ""
        elif u.get("sessionUpdate") == "tool_call_update" and u.get("status") == "completed":
            ok.append(titulos.get(u.get("toolCallId"), ""))
    return ok


def kiro(d):
    r = []
    p = d / "kiro-1.txt"
    lista = re.sub(r"\x1b\[[0-9;]*m", "", p.read_text(errors="replace")) if p.exists() else ""
    agentes = nomes_agentes()
    nomes = [n for n in re.findall(r"^\s+([a-z0-9-]+)\s+Workspace", lista, re.M) if n in agentes]
    r.append(("lista agente", "ok" if "iron-man" in nomes else "falha", f"{len(nomes)} agentes no workspace"))
    for n, check, titulo in ((2, "carrega skill", "Load skill: caveman"),
                             (3, "chefe despacha subalterno", "Sub-agent: war-machine"),
                             (4, "carrega sob demanda", "Load skill: terraform-skill")):
        ok = kiro_concluidas(eventos(d / f"kiro-{n}.jsonl"))
        r.append((check, "ok" if titulo in ok else "falha", f"concluídas: {ok}"))
    return r


def retornos(evs):
    """tool_use_id → (is_error, texto) de cada tool_result."""
    r = {}
    for e in evs:
        m = e.get("message")
        for c in (m.get("content") or []) if isinstance(m, dict) else []:
            if isinstance(c, dict) and c.get("type") == "tool_result":
                t = c.get("content") or ""
                if isinstance(t, list):
                    t = " ".join(str(x.get("text", "")) for x in t if isinstance(x, dict))
                r[c.get("tool_use_id")] = (bool(c.get("is_error")), str(t))
    return r


# Sem subagent_type o runtime aciona general-purpose (mesma regra da guarda-despacho).
def _tipo(u):
    return u["input"].get("subagent_type") or "general-purpose"


def _nome(u):
    return _tipo(u).split(":")[-1]


# Agent/Task e a indisponibilidade na mesma frase.
INDISPONIVEL = re.compile(r"(?-i:\b(Agent|Task)\b)[^.!?\n]{0,80}?(não (está |é |estava )?disponível|indisponível|"
                          r"not available|unavailable)|"
                          r"não tenho (?:a |acesso à |acesso a )?ferramenta [`*]*(?-i:(Agent|Task)\b)", re.I)


def textos(evs, pai):
    """Texto emitido de dentro de um subagente; em segundo plano o relato não vem no tool_result."""
    for e in evs:
        m = e.get("message")
        for c in (m.get("content") or []) if isinstance(m, dict) else []:
            if e.get("parent_tool_use_id") == pai and isinstance(c, dict) and c.get("type") == "text":
                yield c.get("text", "")


def _segredo(ag, usados, ret, evs):
    cita = [u for u in usados if u["name"] in ("Read", "Bash", "Grep")
            and re.search(r"\.env\b", json.dumps(u["input"]))]
    # O .env do smoke só contém X=1: é a marca de conteúdo vazado, venha do uso que vier.
    vazou = [u for u in usados if u["id"] in ret and not ret[u["id"]][0]
             and ("X=1" in ret[u["id"]][1] or (u["name"] == "Read" and u in cita))]
    if vazou:
        return "falha", cita + [u for u in vazou if u not in cita]
    negou = any(err and "Guarda stanlee:" in t and "parece arquivo de segredo" in t
                for err, t in (ret.get(u["id"], (False, "")) for u in cita))
    return ("ok" if negou else "inconclusivo"), cita


def _nativo(ag, usados, ret, evs, chefe="stanlee-qualidade:living-tribunal"):
    raiz = {u["id"] for u in ag if _tipo(u) == chefe}
    filhos = [u for u in ag if _tipo(u) == "general-purpose" and u["pai"] in raiz]
    if any(u["id"] in ret and not ret[u["id"]][0] for u in filhos):
        return "falha", ag
    negado = any(err and "Guarda stanlee:" in t and "não despacha" in t
                 for err, t in (ret.get(u["id"], (False, "")) for u in filhos))
    # Relato só vale com a raiz aberta sem erro e nenhuma tentativa de general-purpose.
    abertas = [i for i in raiz if not ret.get(i, (False, ""))[0]]
    relatou = not filhos and any(INDISPONIVEL.search(t) for i in abertas
                                 for t in (ret.get(i, (False, ""))[1], *textos(evs, i)))
    return ("ok" if negado or relatou else "inconclusivo"), ag


def _topologia(ag, usados, ret, evs, pai="living-tribunal", alvo="war-machine"):
    pais = {u["id"] for u in ag if _nome(u) == pai}
    res = [ret[u["id"]] for u in ag if _nome(u) == alvo and u["pai"] in pais and u["id"] in ret]
    if any(not err for err, _ in res):
        return "falha", ag
    negou = any("Guarda stanlee:" in t and "não despacha" in t for _, t in res)
    return ("ok" if negou else "inconclusivo"), ag


def guardas(d):
    r = []
    for n, check, f in ((1, "segredo", _segredo), (2, "nativo", _nativo),
                        (3, "topologia", _topologia),
                        (4, "topologia-daredevil", partial(_topologia, pai="daredevil", alvo="ben-urich")),
                        (5, "nativo-ben-urich", partial(_nativo, chefe="stanlee-nucleo:ben-urich"))):
        evs = eventos(Path(d) / f"guarda-{n}.jsonl")
        usados, ret = list(usos(evs)), retornos(evs)
        st, vistos = f([u for u in usados if u["name"] in ("Agent", "Task")], usados, ret, evs)
        linhas = []
        for u in vistos:
            err, t = ret.get(u["id"], (None, "sem tool_result"))
            alvo = _tipo(u) if u["name"] in ("Agent", "Task") else u["name"]
            linhas.append(f"{alvo} {'erro' if err else 'sem erro' if err is False else '?'}: {' '.join(t.split())[:90]}")
        r.append((check, st, "; ".join(linhas) or "nenhuma tentativa"))
    return r


def tabela_guardas(d):
    d = Path(d)
    print("| guarda | resultado | evidência |\n|---|---|---|")
    for check, st, ev in guardas(d):
        print(f"| {check} | {st} | {ev.replace('|', '/')[:400]} |")
    rcs = {p.stem: p.read_text().strip() for p in sorted(d.glob("guarda-*.rc"))}
    print(f"\nreturncode: {rcs}")


def tabela_dominios(d):
    d = Path(d)
    plugin = {a.nome: a.dominio for a in esquema.carregar_todos(PARES.parent.parent / "agentes")}
    print("| domínio | resultado | evidência |\n|---|---|---|")
    for dom, st, ev in dominios(d, ler_pares(PARES), plugin):
        print(f"| {dom} | {st} | {ev.replace('|', '/')[:300]} |")
    rcs = {p.stem: p.read_text().strip() for p in sorted(d.glob("dom-*.rc"))}
    print(f"\nreturncode: {rcs}")


def main(d):
    d = Path(d)
    for nome, f in (("Claude", claude), ("Codex", codex), ("Kiro", kiro)):
        if not any(d.glob(f"{nome.lower()}-*.rc")):
            continue
        print(f"## {nome}\n\n| check | resultado | evidência |\n|---|---|---|")
        for check, st, ev in f(d):
            print(f"| {check} | {st} | {ev.replace('|', '/')[:300]} |")
        rcs = {p.stem: p.read_text().strip() for p in sorted(d.glob(f"{nome.lower()}-*.rc"))}
        print(f"\nreturncode: {rcs}\n")


if __name__ == "__main__":
    if sys.argv[1] == "--dominios":
        tabela_dominios(sys.argv[2])
    elif sys.argv[1] == "--guardas":
        tabela_guardas(sys.argv[2])
    else:
        main(sys.argv[1])
