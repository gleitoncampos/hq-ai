#!/usr/bin/env python3
"""Gate de termos: falha se algum termo da lista aparece no conteúdo, no caminho
ou (com --historico) no histórico git. Uso:

    verificar.py --termos ARQ [--historico] [--stdin] [--permitir-autor EMAIL]... RAIZ...
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

IGNORAR = {".git", "__pycache__"}


def carregar_termos(arq):
    termos = []
    for linha in Path(arq).read_text(encoding="utf-8").splitlines():
        if linha.strip() and not linha.startswith("#"):
            termos.append((linha, re.compile(linha, re.IGNORECASE)))
    return termos


def checar(rotulo, texto, termos, achados):
    for n, linha in enumerate(texto.splitlines(), 1):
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
            checar(rel, texto, termos, achados)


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
    checar("historico-diff", git_log("-p", "--format="), termos, achados)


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
