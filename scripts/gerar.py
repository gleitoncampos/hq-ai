#!/usr/bin/env python3
"""Gera os adaptadores de runtime. Uso: gerar.py --runtime claude|codex|kiro --saida DIR"""
import argparse
import shutil
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MANIFESTO = ".stanlee-gerado"
sys.path.insert(0, str(RAIZ / "scripts"))
sys.path.insert(0, str(RAIZ))
import dependencias  # noqa: E402
import esquema  # noqa: E402


def sincronizar(gerar, saida):
    """Gera em pasta vazia e copia para `saida`; apaga o que a geração anterior criou e esta não.

    Só apaga caminho listado no manifesto da geração anterior: arquivo de terceiro em `saida` fica.
    """
    saida = Path(saida)
    manifesto = saida / MANIFESTO
    antigos = set(manifesto.read_text(encoding="utf-8").splitlines()) if manifesto.is_file() else set()
    with tempfile.TemporaryDirectory() as tmp:
        gerar(Path(tmp))
        novos = sorted(p.relative_to(tmp).as_posix() for p in Path(tmp).rglob("*") if p.is_file())
        for r in novos:
            (saida / r).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(Path(tmp) / r, saida / r)
    for r in sorted(antigos - set(novos) - {""}):
        alvo = saida / r
        if alvo.is_file() and saida.resolve() in alvo.resolve().parents:
            alvo.unlink()
            for pasta in alvo.parents:
                if pasta == saida or any(pasta.iterdir()):
                    break
                pasta.rmdir()
    manifesto.write_text("".join(f"{r}\n" for r in novos), encoding="utf-8")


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
    sincronizar(lambda destino: adaptador.gerar(agentes, RAIZ / "skills", destino), args.saida)
    print(f"{len(agentes)} agentes gerados para {args.runtime} em {args.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
