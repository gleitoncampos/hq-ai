#!/usr/bin/env python3
"""Gate de termos: falha se algum termo da lista aparece no conteúdo, no caminho
ou (com --historico) no histórico git. Exceção única: o endereço (`repo`) das skills de
ENDERECO_LIVRE, só no campo `repo` de dependencias.json e na célula dele na tabela do README.md. Uso:

    verificar.py --termos ARQ [--historico] [--stdin] [--permitir-autor EMAIL]... RAIZ...
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

IGNORAR = {".git", "__pycache__"}
ENDERECO_LIVRE = ("deep-research-pro", "adversarial-analysis-pro")


def enderecos(raiz):
    """Skill de ENDERECO_LIVRE → `repo` declarado em dependencias.json da raiz."""
    arq = Path(raiz) / "dependencias.json"
    deps = json.loads(arq.read_text(encoding="utf-8")) if arq.is_file() else {}
    return {s: deps[s]["repo"] for s in ENDERECO_LIVRE if s in deps and deps[s].get("repo")}


def mascarar(rel, linha, livres):
    """Tira da linha o endereço liberado, se ela for exatamente o lugar dele; o resto da linha segue checado."""
    for skill, repo in livres.items():
        if rel == "dependencias.json" and linha.strip() in (f'"repo": "{repo}"', f'"repo": "{repo}",'):
            return linha.replace(repo, "", 1)
        celula = f"| `{skill}` | {repo} |"
        if rel == "README.md" and linha.startswith(celula):
            return linha.replace(celula, f"| `{skill}` |  |", 1)
    return linha


def carregar_termos(arq):
    termos = []
    for linha in Path(arq).read_text(encoding="utf-8").splitlines():
        if linha.strip() and not linha.startswith("#"):
            termos.append((linha, re.compile(linha, re.IGNORECASE)))
    return termos


def checar(rotulo, texto, termos, achados, rel=None, livres=None):
    for n, linha in enumerate(texto.splitlines(), 1):
        if livres:
            linha = mascarar(rel, linha, livres)
        for nome, rx in termos:
            if rx.search(linha):
                achados.append(f"{rotulo}:{n}: {nome}")


def varrer_raiz(raiz, termos, achados):
    raiz = Path(raiz)
    for dirpath, dirnames, filenames in os.walk(raiz):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORAR
                             and (Path(dirpath) / d).relative_to(raiz).as_posix() != "dist")
        for nome in sorted(filenames):
            caminho = Path(dirpath) / nome
            rel = caminho.relative_to(raiz).as_posix()
            checar(f"caminho {rel}", rel, termos, achados)
            texto = caminho.read_bytes().decode("utf-8", errors="ignore")
            checar(rel, texto, termos, achados, rel, enderecos(raiz))


def identidade(nome, email, permitidos):
    """Campos de um par nome/e-mail que ainda precisam de checagem."""
    if email not in permitidos:
        return [nome, email]
    usuario = email.split("@")[0].split("+")[-1]
    return [] if nome == usuario else [nome]


def varrer_historico(raiz, termos, achados, permitidos=frozenset()):
    def git_log(*args):
        return subprocess.run(["git", "-C", str(raiz), "log", "--all", *args],
                              capture_output=True, text=True, errors="ignore").stdout

    campos = git_log("--format=%an%x00%ae%x00%cn%x00%ce%x00%s %b%x00").split("\0")
    meta = []
    for i in range(0, len(campos) - 1, 5):
        an, ae, cn, ce, mensagem = campos[i:i + 5]
        meta.append(" ".join(identidade(an.lstrip("\n"), ae, permitidos)
                             + identidade(cn, ce, permitidos)))
        meta.append(mensagem)
    checar("historico-meta", "\n".join(meta), termos, achados)
    livres, arquivo, diff = enderecos(raiz), None, []
    for linha in git_log("-p", "--format=").splitlines():
        if linha.startswith("diff --git "):
            arquivo = linha.rsplit(" b/", 1)[-1]
        elif linha[:1] in "+- " and not linha.startswith(("+++ ", "--- ")):
            linha = linha[0] + mascarar(arquivo, linha[1:], livres)
        diff.append(linha)
    checar("historico-diff", "\n".join(diff), termos, achados)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--termos", required=True)
    ap.add_argument("--historico", action="store_true")
    ap.add_argument("--stdin", action="store_true")
    ap.add_argument("--permitir-autor", action="append", default=[], metavar="EMAIL")
    ap.add_argument("raizes", nargs="*")
    a = ap.parse_args(argv)
    termos = carregar_termos(a.termos)
    achados = []
    for raiz in a.raizes:
        varrer_raiz(raiz, termos, achados)
        if a.historico:
            varrer_historico(raiz, termos, achados, frozenset(a.permitir_autor))
    if a.stdin:
        checar("stdin", sys.stdin.read(), termos, achados)
    for linha in achados:
        print(linha)
    print(f"{len(achados)} ocorrências")
    return 1 if achados else 0


if __name__ == "__main__":
    sys.exit(main())
