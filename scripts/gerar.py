#!/usr/bin/env python3
"""Gera os adaptadores de runtime. Uso: gerar.py --runtime claude|codex|kiro --saida DIR"""
import argparse
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
sys.path.insert(0, str(RAIZ))
import dependencias  # noqa: E402
import esquema  # noqa: E402


def main(argv):
    p = argparse.ArgumentParser()
    p.add_argument("--runtime", choices=["claude", "codex", "kiro"], required=True)
    p.add_argument("--saida", required=True)
    args = p.parse_args(argv)
    agentes = esquema.carregar_todos(RAIZ / "agentes")
    erros = [e for a in agentes for e in esquema.validar(a, RAIZ)]
    if erros:
        print("\n".join(erros))
        return 1
    deps = esquema.dependencias(RAIZ)
    faltam = dependencias.faltantes(agentes, deps, args.runtime, Path.home())
    if faltam:
        print(f"faltam {len(faltam)} skills de terceiro para {args.runtime}; instale com:")
        print("\n".join(dependencias.comando(s, deps[s], args.runtime) for s in faltam))
        return 1
    for s in dependencias.divergentes(agentes, deps, args.runtime, Path.home()):
        print(f"aviso: {s} difere da versão revisada ({deps[s]['commit'][:7]}); releia antes de usar")
    if args.runtime == "claude":
        from adaptadores import claude as adaptador
    elif args.runtime == "codex":
        from adaptadores import codex as adaptador
    else:
        from adaptadores import kiro as adaptador
    adaptador.gerar(agentes, RAIZ / "skills", Path(args.saida))
    print(f"{len(agentes)} agentes gerados para {args.runtime} em {args.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
