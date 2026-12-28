"""Confere a topologia de despacho dos agentes e gera ROTEAMENTO.md.

Uso: python3 scripts/roteamento.py [agentes/] [--esperado inventario.json]

Despacho de agente de apoio só passa com o par em apoio-despachos.json (na raiz,
ao lado da pasta de agentes) ou, com --esperado, na origem. Pasta de agentes
inválida ou vazia: rc 2, sem escrever ROTEAMENTO.md.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import esquema  # noqa: E402


def arestas(agentes):
    return {(a.nome, d) for a in agentes for d in a.despacha}


def verificar(agentes, permitidas=frozenset()):
    """permitidas: arestas que um apoio pode ter (apoio-despachos.json e origem)."""
    nomes = {a.nome for a in agentes}
    erros = []
    for a in agentes:
        for d in a.despacha:
            if d not in nomes and d not in esquema.ALVOS_NATIVOS:
                erros.append(f"{a.nome}: alvo inexistente {d}")
            if a.papel != "chefe" and (a.nome, d) not in permitidas:
                erros.append(f"{a.nome}: apoio despacha {d} sem aresta na origem")
    return erros


def carregar_apoio(arq):
    """Pares [apoio, alvo] de um JSON; arquivo ausente vale conjunto vazio."""
    if not arq.is_file():
        return set()
    return {(a, d) for a, d in json.loads(arq.read_text(encoding="utf-8"))}


def tabela(agentes):
    linhas = ["# Roteamento", "", "Gerado por `scripts/roteamento.py`.", "",
              "| agente | domínio | papel | despacha |", "|---|---|---|---|"]
    for a in sorted(agentes, key=lambda x: (x.dominio, x.nome)):
        linhas.append(f"| {a.nome} | {a.dominio} | {a.papel} | {', '.join(sorted(a.despacha)) or '—'} |")
    return "\n".join(linhas) + "\n"


def main(argv):
    args = argv[1:]
    esperado = None
    if "--esperado" in args:
        i = args.index("--esperado")
        esperado = json.loads(Path(args[i + 1]).read_text(encoding="utf-8"))
        del args[i:i + 2]
    pasta = Path(args[0] if args else "agentes")
    agentes = esquema.carregar_todos(pasta) if pasta.is_dir() else []
    if not agentes:
        print(f"pasta de agentes inválida: {pasta}", file=sys.stderr)
        return 2
    raiz = pasta.resolve().parent
    esperadas = {(a["nome_novo"], d) for a in esperado for d in a["despacha_novo"]} if esperado else set()
    erros = verificar(agentes, carregar_apoio(raiz / "apoio-despachos.json") | esperadas)
    if esperado is not None:
        atual = arestas(agentes)
        erros += [f"aresta nova: {x} -> {y}" for x, y in sorted(atual - esperadas)]
        erros += [f"aresta perdida: {x} -> {y}" for x, y in sorted(esperadas - atual)]
    (raiz / "ROTEAMENTO.md").write_text(tabela(agentes), encoding="utf-8")
    for e in erros:
        print(e)
    print(f"{len(erros)} erros")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
