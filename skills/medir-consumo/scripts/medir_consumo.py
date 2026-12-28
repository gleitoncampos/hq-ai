"""Mede tokens de um transcript .jsonl de sessao (principal + subagentes).

Uso: python3 -I medir_consumo.py /caminho/do/<session-id>.jsonl
Imprime so contagens; nunca conteudo de mensagem. Stdlib, sem rede.
"""
import json
import pathlib
import sys
from collections import defaultdict

CAMPOS = ("input_tokens", "output_tokens",
          "cache_read_input_tokens", "cache_creation_input_tokens")
PESOS = {"input_tokens": 1.0, "output_tokens": 5.0,
         "cache_read_input_tokens": 0.1, "cache_creation_input_tokens": 2.0}


def linhas_json(caminho):
    for linha in pathlib.Path(caminho).read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        try:
            yield json.loads(linha)
        except ValueError:
            continue


def mede(caminho):
    """Devolve (totais, ponderado, turnos, reservas, descartes) de UM arquivo."""
    turnos = {}
    reservas = descartes = 0
    for d in linhas_json(caminho):
        if not isinstance(d, dict):
            continue
        if d.get("type") not in ("assistant", "user") or d.get("isVirtual"):
            continue
        if d.get("isApiErrorMessage"):
            continue
        m = d.get("message") or {}
        u = m.get("usage") if isinstance(m, dict) else None
        if not u:
            continue
        chave = m.get("id")
        if not chave:                    # uuid so como reserva, e ela e contada
            chave = d.get("uuid")
            if not chave:                # sem as duas chaves: nao some calado
                descartes += 1
                continue
            reservas += 1
        turnos[chave] = {c: u.get(c, 0) or 0 for c in CAMPOS}   # dedupe
    totais = defaultdict(int)
    ponderado = 0.0
    for t in turnos.values():
        for c in CAMPOS:
            totais[c] += t[c]
            ponderado += t[c] * PESOS[c]
    return dict(totais), ponderado, len(turnos), reservas, descartes


def despachos(caminho):
    """Despachos de `Agent`/`Task` no arquivo que NAO voltaram com erro."""
    pedidos, erros = set(), set()
    for d in linhas_json(caminho):
        if not isinstance(d, dict):
            continue
        m = d.get("message")
        conteudo = m.get("content") if isinstance(m, dict) else None
        if not isinstance(conteudo, list):
            continue
        for b in conteudo:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use" and b.get("name") in ("Agent", "Task"):
                pedidos.add(b.get("id"))
            elif b.get("type") == "tool_result" and b.get("is_error"):
                erros.add(b.get("tool_use_id"))
    return len(pedidos - erros)


def nome_do_agente(f):
    """`agentType` do `.meta.json` ao lado; sem ele, o nome do arquivo."""
    try:
        meta = json.loads(f.with_suffix(".meta.json").read_text(encoding="utf-8"))
        return meta.get("agentType") or f.stem
    except (OSError, ValueError, AttributeError):
        return f.stem


def main(principal):
    p = pathlib.Path(principal)
    sub = p.with_suffix("")
    arquivos_sub = sorted(sub.rglob("*.jsonl")) if sub.is_dir() else []
    pedidos = despachos(p)
    medidas = [("main", mede(p))] + [(nome_do_agente(f), mede(f)) for f in arquivos_sub]
    # Falha em voz alta: "0" com cara de medido e o pior desfecho.
    if medidas[0][1][2] == 0:
        print("ERRO\to principal nao tem nenhum turno com usage: medicao invalida: nenhum numero valido")
        sys.exit(2)
    if pedidos and not arquivos_sub:
        print(f"ERRO\to principal despachou {pedidos} agente(s) e nao ha arquivo de subagente: "
              "medicao invalida: nenhum numero valido")
        sys.exit(2)
    bruto_main = bruto_sub = 0
    pond_main = pond_sub = 0.0
    for i, (nome, (totais, ponderado, turnos, reservas, descartes)) in enumerate(medidas):
        bruto = sum(totais.values())
        if i == 0:                       # o principal e sempre o primeiro
            bruto_main, pond_main = bruto, ponderado
        else:
            bruto_sub += bruto
            pond_sub += ponderado
        print(f"{nome}\tbruto={bruto}\tponderado={ponderado:.0f}\tturnos={turnos}"
              f"\treserva_uuid={reservas}\tdescartes={descartes}\t{dict(totais)}")
    print(f"despachos_main={pedidos}\tarquivos_subagente={len(arquivos_sub)}")
    if len(arquivos_sub) < pedidos:
        print(f"AVISO\t{pedidos} despacho(s) no principal e {len(arquivos_sub)} arquivo(s) de "
              "subagente: o pacote leva a ressalva")
    print(f"TOTAL\tbruto={bruto_main + bruto_sub} (main {bruto_main} + subagentes {bruto_sub})"
          f"\tponderado={pond_main + pond_sub:.0f} "
          f"(main {pond_main:.0f} + subagentes {pond_sub:.0f})")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("uso: python3 -I medir_consumo.py /caminho/do/<session-id>.jsonl")
        sys.exit(1)
    main(sys.argv[1])
