#!/usr/bin/env python3
"""Esquema neutro dos agentes (ver ESQUEMA.md). Uso: esquema.py agentes/"""
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

DOMINIOS = {"nucleo", "dados", "dev", "infra", "privacidade", "manutencao", "marketing",
            "operacoes", "organizacao", "produto", "qualidade"}
CONECTORES = {"calendario", "email", "design", "tracker", "observabilidade", "navegador", "nuvem", "analytics", "publicacao", "documentos"}
CAPACIDADES = {"leitura", "escrita", "shell", "despacho", "rede"} | {f"conector:{c}" for c in CONECTORES}
NIVEIS = {"rapido", "medio", "forte"}
PAPEIS = {"chefe", "apoio"}
ALVOS_NATIVOS = {"general-purpose"}
LISTAS = ("skills", "capacidades", "despacha")
OPCIONAIS = ("skills_sob_demanda",)
ESCALARES = ("nome", "dominio", "papel", "descricao", "nivel")


@dataclass
class Agente:
    caminho: Path
    nome: str = ""
    dominio: str = ""
    papel: str = ""
    descricao: str = ""
    nivel: str = ""
    skills: list = field(default_factory=list)
    capacidades: list = field(default_factory=list)
    despacha: list = field(default_factory=list)
    skills_sob_demanda: list = field(default_factory=list)
    corpo: str = ""
    ausentes: list = field(default_factory=list)


def _escalar(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1]
    return v


def carregar(caminho):
    caminho = Path(caminho)
    texto = caminho.read_text(encoding="utf-8")
    _, bloco, corpo = texto.split("---\n", 2)
    a = Agente(caminho=caminho, corpo=corpo)
    vistos, atual = set(), None
    for linha in bloco.splitlines():
        if linha.startswith("  - ") and atual:
            getattr(a, atual).append(_escalar(linha[4:]))
            continue
        chave, _, valor = linha.partition(":")
        chave, valor = chave.strip(), valor.strip()
        vistos.add(chave)
        atual = None
        if chave in (*LISTAS, *OPCIONAIS):
            setattr(a, chave, [])
            atual = None if valor == "[]" else chave
        elif chave in ESCALARES:
            setattr(a, chave, _escalar(valor))
    a.ausentes = [c for c in (*ESCALARES, *LISTAS) if c not in vistos]
    return a


def dependencias(raiz):
    """Skills de terceiro declaradas em raiz/dependencias.json."""
    arq = Path(raiz) / "dependencias.json"
    return json.loads(arq.read_text(encoding="utf-8")) if arq.is_file() else {}


def citadas(a, raiz):
    """Nomes entre crases no corpo que são skills em raiz/skills ou em dependencias.json."""
    deps = dependencias(raiz)
    return {n for n in re.findall(r"`([a-z0-9][a-z0-9-]*)`", a.corpo)
            if n in deps or (Path(raiz) / "skills" / n / "SKILL.md").is_file()}


def validar(a, raiz):
    raiz, erros = Path(raiz), []
    if a.ausentes:
        erros.append(f"campos ausentes: {a.ausentes}")
    if a.nome != a.caminho.stem:
        erros.append(f"nome '{a.nome}' difere do arquivo '{a.caminho.stem}'")
    if a.dominio not in DOMINIOS:
        erros.append(f"dominio inválido: {a.dominio}")
    elif a.caminho.parent.name != a.dominio:
        erros.append(f"dominio '{a.dominio}' difere da pasta '{a.caminho.parent.name}'")
    if a.papel not in PAPEIS:
        erros.append(f"papel inválido: {a.papel}")
    if a.nivel not in NIVEIS:
        erros.append(f"nivel inválido: {a.nivel}")
    if "NÃO use" not in a.descricao:
        erros.append("descricao sem 'NÃO use'")
    for c in a.capacidades:
        if c not in CAPACIDADES:
            erros.append(f"capacidade inválida: {c}")
    if a.despacha and "despacho" not in a.capacidades:
        erros.append("despacha sem capacidade 'despacho'")
    deps = dependencias(raiz)
    for s in (*a.skills, *a.skills_sob_demanda):
        if s not in deps and not (raiz / "skills" / s / "SKILL.md").is_file():
            erros.append(f"skill inexistente: {s}")
        if s in deps and (raiz / "skills" / s / "SKILL.md").is_file():
            erros.append(f"skill em skills/ e em dependencias.json: {s}")
    for s in sorted(citadas(a, raiz) - set(a.skills) - set(a.skills_sob_demanda)):
        erros.append(f"skill citada sem declarar: {s}")
    for s in sorted(set(a.skills) & set(a.skills_sob_demanda)):
        erros.append(f"skill em skills e skills_sob_demanda: {s}")
    if any(c.startswith("conector:") for c in a.capacidades) and "Conector ausente" not in a.corpo:
        erros.append("conector sem cláusula 'Conector ausente'")
    if any(s in deps for s in (*a.skills, *a.skills_sob_demanda)) and "Skill ausente" not in a.corpo:
        erros.append("skill de terceiro sem cláusula 'Skill ausente'")
    return erros


def carregar_todos(pasta):
    return [carregar(p) for p in sorted(Path(pasta).glob("*/*.md"))]


def main(argv):
    pasta = Path(argv[1] if len(argv) > 1 else "agentes")
    raiz = pasta.resolve().parent
    total = 0
    for a in carregar_todos(pasta):
        for e in validar(a, raiz):
            print(f"{a.caminho}: {e}")
            total += 1
    print(f"{total} erros")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
