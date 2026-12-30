"""Consulta avisos de vulnerabilidade de um produto, ou de um pacote, numa versao.

Uso: python3 -I consultar.py produto <chave> <versao>
     python3 -I consultar.py pacote <ecossistema> <nome> <versao>
Imprime JSON. Sai com 0 em qualquer veredito e com 2 em uso errado ou produto desconhecido.
Stdlib. So produto (ou pacote), versao e numero de CVE saem para as fontes. Na duvida, `conferir`.
"""
import argparse
import http.client
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.parse import urlencode, urlsplit

PRODUTOS = json.loads((pathlib.Path(__file__).resolve().parent.parent / "references" / "produtos.json")
                      .read_text(encoding="utf-8"))
HOSTS = {"services.nvd.nist.gov", "api.github.com", "filestore.fortinet.com", "endoflife.date",
         "www.cisa.gov", "api.first.org", "api.osv.dev"}
URL_NVD = "https://services.nvd.nist.gov/rest/json/cves/2.0"
URL_RSS = "https://filestore.fortinet.com/fortiguard/rss/ir.xml"
URL_KEV = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
URL_EPSS = "https://api.first.org/data/v1/epss"
URL_OSV = "https://api.osv.dev/v1/query"
NOTA_RSS = "só os avisos do RSS (50 mais recentes na medição de 2026-12-29)"
CSAF_LINK = "{https://fortiguard.fortinet.com/rss/ns/csaf}link"
NVD_NOME = "NVD, busca por nome"
ENRIQUECEM = {"CISA KEV", "FIRST EPSS", "endoflife.date"}      # enriquecem, nao detectam
RESOLVIDOS = {"fixed", "first_fixed", "recommended"}          # estados do CSAF que nao deixam duvida
GRAVIDADE = ("afeta", "conferir", "passou", "nao_afeta")       # da pior para a melhor
# `passou` so existe entre `_faixa_nvd` e `_fundir`: `conferir` que cede a avaliacao do fabricante.
# Fonte fora do ar ou com resposta em forma inesperada: as duas sao `falhou`.
FALHAS = (OSError, ValueError, LookupError, TypeError, AttributeError, ET.ParseError)

NUM = r"\d+(?:\.\d+)*"
VER = NUM + r"(?:-[A-Za-z]{2,}[.-]?\d*)?"
RE_LIMITE = re.compile(rf"(<=|>=|<|>|=)\s*({VER})")
RE_PAR = re.compile(rf"(>=?\s*{VER})\s+(?=<)")
RE_INTERVALO = re.compile(rf"({VER})(?:\s+-\s+|\s*–\s*)({VER})")
RE_RAMO = re.compile(rf"({NUM})(?:\.[xX]| all versions)")
RE_CORRIGIDO = re.compile(rf"(?:>=|=>)?\s*({VER})")
RE_CURINGA = re.compile(r"[\s*,|<>=^]|latest|(?:^|[.-])x(?:$|[.-])", re.I)
RE_CVE = re.compile(r"CVE-\d{4}-\d{4,}")


# --- Faixa de versao -------------------------------------------------------

def _bruto(versao):
    return tuple(int(x) for x in re.match(NUM, versao)[0].split("."))


def _corta(n):
    """Sem os zeros do fim: 2.19.6 = 2.19.6.0."""
    while n and n[-1] == 0:
        n = n[:-1]
    return n


def _numeros(versao):
    """`6.3.0-rc.2` -> ((6, 3), True); o segundo diz se ha sufixo."""
    return _corta(_bruto(versao)), not re.fullmatch(NUM, versao)


def _ramo(n):
    return (n + (0, 0))[:2]


def _abrevia(v, limite):
    """`7.4` diante de 7.4.3: pode ser a 7.4.0 ou o ramo inteiro."""
    p = _bruto(limite)
    return len(p) < len(v) and v[:len(p)] == p


def _dentro(v, op, limite):
    """True, False ou None (nao da para saber). `v` = numeros da versao, com os zeros."""
    n, sufixo = _numeros(limite)
    if op in ("<=", "=") and _abrevia(v, limite):
        return None
    v = _corta(v)
    if v == n and sufixo:
        return None
    return {"<": v < n, "<=": v <= n, ">": v > n, ">=": v >= n, "=": v == n}[op]


def _e(*r):
    return False if False in r else None if None in r else True


def _ou(r):
    return True if True in r else None if None in r else False


def _por_ramo(v, limites):
    """Um limite superior por ramo X.Y; `limites` = [(op, versao)]. Um so: comparacao direta."""
    if len(limites) == 1:
        return _dentro(v, *limites[0])
    if any(_abrevia(v, l[1]) for l in limites):
        return None
    proprios = {_dentro(v, *l) for l in limites if _ramo(_bruto(l[1])) == _ramo(v)}
    if proprios:
        return proprios.pop() if len(proprios) == 1 else None
    numeros = [_numeros(l[1])[0] for l in limites]
    return True if _corta(v) < min(numeros) else False if _corta(v) > max(numeros) else None


def _nao_cobre_o_ramo(v, limites):
    """`< 7.1.0, < 7.2.0` diante da 7.1.5: 7.2.0 nao cobre nada da 7.2, entao pode falar da 7.1."""
    x, y = _ramo(v)
    zerado = lambda l: len(_numeros(l[1])[0]) <= 2     # X.Y.0
    acima = [l for l in limites if _ramo(_bruto(l[1])) > (x, y)]
    proprio = any(zerado(l) for l in limites if _ramo(_bruto(l[1])) == (x, y))
    return bool(acima) and (proprio or any(zerado(l) and _ramo(_bruto(l[1])) in ((x, y + 1), (x + 1, 0))
                                           for l in acima))


def _partes(texto):
    texto = RE_PAR.sub(r"\1,", texto or "")            # `>= 3.0.0 < 3.7.0` e o mesmo par com virgula
    return [re.sub(r"\s*\(\?\)$", "", p.strip()) for p in re.split(r"[,;|]", texto) if p.strip()]


def _so_inferior(v, limite, corrigido):
    r = _dentro(v, *limite)
    if r is not True:
        return r
    partes = _partes(corrigido)
    if not partes:
        return True
    versoes = [m and m[1] for m in map(RE_CORRIGIDO.fullmatch, partes)]
    if not all(versoes) or any(_numeros(x)[0] < _numeros(limite[1])[0] for x in versoes):
        return None                                    # ilegivel, ou corrigida antes de comecar
    return _por_ramo(v, [("<", x) for x in versoes])


def _corrigidas(corrigido):
    """Numeros de cada parte da lista de corrigidas; None na parte ilegivel."""
    return [m and _bruto(m[1]) for m in map(RE_CORRIGIDO.fullmatch, _partes(corrigido))]


def _trechos(faixa):
    """(inicio, fim, inclusivo) de cada trecho afetado que tem fim. Limite superior isolado comeca no seu ramo."""
    trechos, pendente = [], None
    for parte in _partes(faixa):
        limite = RE_LIMITE.fullmatch(parte)
        if limite and limite[1][0] == "<":
            fim = _bruto(limite[2])
            trechos.append((pendente or _ramo(fim), fim, limite[1] == "<="))
        elif m := RE_INTERVALO.fullmatch(parte):
            trechos.append((_bruto(m[1]), _bruto(m[2]), True))
        elif m := RE_RAMO.fullmatch(parte):
            ramo = _bruto(m[1])
            trechos.append((ramo, ramo[:-1] + (ramo[-1] + 1,), False))
        elif m := re.fullmatch(rf"(?:=\s*)?({VER})", parte):
            trechos.append((_bruto(m[1]), _bruto(m[1]), True))
        pendente = _bruto(limite[2]) if limite and limite[1][0] == ">" else None
    return [(_corta(inicio), _corta(fim), inclusivo) for inicio, fim, inclusivo in trechos]


def _passou_do_texto(v, faixa, corrigido):
    """Com corrigida ilegivel: a versao e maior que todo numero da faixa e da lista."""
    if any(not re.search(NUM, p) for p in _partes(corrigido)):
        return False
    citados = re.findall(NUM, corrigido)
    return not any(_abrevia(v, c) for c in citados) \
        and _corta(v) > max(_numeros(x)[0] for x in citados + re.findall(VER, faixa))


def _ultimo_fim(v, trechos):
    """(fim, inclusivo) do ultimo trecho encerrado antes da versao, ou None."""
    return max(((f, inclusivo) for _, f, inclusivo in trechos if f <= _corta(v)), default=None)


def _passou_do_fim(v, faixa, corrigido=None):
    """Sem corrigida e logo depois de um fim inclusivo, no mesmo ramo: `<= 7.2.2` nao diz que a 7.2.3 corrige.

    O ramo e a versao sem o ultimo numero, ate dois: 7.2.3 -> 7.2; no PostgreSQL, 16.4 -> 16."""
    fim = _ultimo_fim(v, _trechos(faixa))
    ramo = v[:max(1, min(2, len(v) - 1))]
    return bool(not _partes(corrigido) and fim and fim[1] and (fim[0] + (0, 0))[:len(ramo)] == ramo)


def _confirmam(v, faixa, corrigido):
    """A versao esta fora da faixa: as corrigidas confirmam? True, False, ou None se o aviso nao traz lista.

    Confirmam quando (1) ha corrigida no vao, isto e, do fim do ultimo trecho encerrado antes da versao ate
    a propria versao, e (2) nenhuma corrigida maior que a versao pode valer para ela. Uma corrigida maior nao
    vale para a versao se fecha um trecho que comeca depois dela, ou se e de outro ramo e a corrigida do vao e
    do ramo da versao. Versao anterior a tudo o que a faixa cita dispensa (1) e so tem (2) no proprio ramo.
    Lista ilegivel segue (2) na versao anterior a tudo; fora dai so confirma a maior que todo numero citado, com
    o maior numero da lista depois do fim do ultimo trecho encerrado. Versao exata nao conta como trecho que comeca
    depois: ela nao diz onde o trecho comeca."""
    if not _partes(corrigido):
        return None
    numeros = [_bruto(x) for x in re.findall(VER, faixa)]
    n = _corta(v)
    antes = bool(numeros) and n < min(map(_corta, numeros))      # a falha ainda nao tinha entrado
    trechos = _trechos(faixa)
    fim = _ultimo_fim(v, trechos)
    depois_do_fim = lambda c: not fim or c > fim[0] or c == fim[0] and not fim[1]
    corrigidas = _corrigidas(corrigido)
    if not all(corrigidas):
        corrigidas = [_bruto(x) for x in re.findall(NUM, corrigido)]
        if not antes:
            return _passou_do_texto(v, faixa, corrigido) and depois_do_fim(max(map(_corta, corrigidas)))
    corrigidas = [_corta(c) for c in corrigidas]
    no_vao = [c for c in corrigidas if c <= n and depois_do_fim(c)]
    if not (antes or no_vao):
        return False
    do_ramo = antes or any(_ramo(c) == _ramo(v) for c in no_vao)
    futuros = [f for inicio, f, _ in trechos if n < inicio < f]      # versao exata nao diz onde comeca
    return not any(_ramo(c) == _ramo(v) or not do_ramo for c in corrigidas
                   if c > n and not any(_ramo(c) == _ramo(f) and c >= f for f in futuros))


def _avaliar(v, faixa, corrigido):
    pares, soltos, inferiores, superiores = [], [], [], []     # pares e soltos: ja avaliados
    inicios = []                                       # onde comeca cada par
    pendente = None                                    # inferior a espera do superior do par

    def par(inicio, fim):
        (a, sa), (b, sb) = _numeros(inicio[1]), _numeros(fim[1])
        if b < a or (a == b and not (sa or sb) and (inicio[0], fim[0]) != (">=", "<=")):
            return None                                # invertido ou vazio
        return _e(_dentro(v, *inicio), _dentro(v, *fim))
    for parte in _partes(faixa):
        limite = RE_LIMITE.fullmatch(parte)
        if re.fullmatch(r"(?:<=|<|=)?\s*[0.]+", parte):
            return None                                # `< 0`, `0`: marcador, nao faixa
        if limite and limite[1] in ("<", "<="):
            if pendente:
                pares.append(par(pendente, limite.groups()))
                inicios.append(_numeros(pendente[1])[0])
                pendente = None
            else:
                superiores.append(limite.groups())
            continue
        if pendente:
            inferiores.append(pendente)
            pendente = None
        if limite and limite[1] in (">", ">="):
            pendente = limite.groups()
        elif limite:
            soltos.append(_dentro(v, *limite.groups()))
        elif m := RE_INTERVALO.fullmatch(parte):
            soltos.append(par((">=", m[1]), ("<=", m[2])))
        elif m := RE_RAMO.fullmatch(parte):
            ramo = _bruto(m[1])
            soltos.append((v + (0,) * len(ramo))[:len(ramo)] == ramo)
        elif re.fullmatch(VER, parte):
            soltos.append(_dentro(v, "=", parte))
        else:
            return None
    if pendente:
        inferiores.append(pendente)
    if inferiores:
        return _so_inferior(v, inferiores[0], corrigido) \
            if len(inferiores) == 1 and not (pares or soltos or superiores) else None
    if superiores and not pares and not soltos:
        r = _por_ramo(v, superiores)
        if r is False and _nao_cobre_o_ramo(v, superiores) and not _confirmam(v, faixa, corrigido):
            return None                                # leitura duvidosa: so com as corrigidas confirmando
        return r
    if len(superiores) == 1 and not soltos:            # `< 2.19.6, >= 3.0.0 < 3.7.0`
        solto = _dentro(v, *superiores[0])
        if solto and _numeros(superiores[0][1])[0] > min(inicios):
            solto = None                               # `>= 7.0.0, < 7.1.12, < 7.2.2`: "ou", ou um por ramo?
        return _ou(pares + [solto])
    return _ou(pares + soltos) if (pares or soltos) and not superiores else None


def _pela_faixa(versao, faixa, corrigido=None):
    if not re.fullmatch(NUM, versao) or not faixa:
        return "conferir"
    return {True: "afeta", False: "nao_afeta", None: "conferir"}[_avaliar(_bruto(versao), faixa, corrigido)]


def situacao(versao, faixa, corrigido=None):
    """`afeta`, `nao_afeta` ou `conferir`. Regras em references/fontes.md."""
    s = _pela_faixa(versao, faixa, corrigido)
    if s == "nao_afeta":
        aviso = _bruto(versao), faixa, corrigido
        if _confirmam(*aviso) is False or _passou_do_fim(*aviso):
            return "conferir"
    return s


def _pior(situacoes):
    return min(situacoes, key=GRAVIDADE.index)


# --- Rede ------------------------------------------------------------------

def _conferir_host(url):
    p = urlsplit(url)
    if p.scheme != "https" or p.netloc not in HOSTS:
        raise OSError("endereço fora da lista de fontes")


class _MesmosHosts(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _conferir_host(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _abrir(pedido):
    with urllib.request.build_opener(_MesmosHosts).open(pedido, timeout=30) as r:
        return r.read(), dict(r.headers)


def baixar(url, corpo=None):
    """Ponto unico de rede: (conteudo, cabecalhos), ou OSError."""
    dados = None if corpo is None else json.dumps(corpo).encode()
    pedido = urllib.request.Request(url, dados, {"User-Agent": "fontes-cve", "Content-Type": "application/json"})
    for tentativa in (1, 2):
        try:
            return _abrir(pedido)
        except urllib.error.HTTPError as e:
            e.close()
            if tentativa == 2 or not (e.code == 429 or e.code >= 500):
                raise
            time.sleep(6)                              # a NVD sem chave aceita cerca de 5 pedidos em 30 s
        except http.client.HTTPException as e:         # corpo cortado nao e OSError
            raise OSError(f"resposta incompleta: {type(e).__name__}") from e


def _pedir(baixar, url, corpo=None):
    _conferir_host(url)
    return baixar(url, corpo)


def _json(baixar, url, corpo=None):
    return json.loads(_pedir(baixar, url, corpo)[0])


# --- Fontes que detectam ---------------------------------------------------
# Cada uma acrescenta em `avisos`: se cair no meio, o que ja veio continua valendo.

def _aviso(fonte, id_, cve, faixas, situacoes, corrigido, cvss, url):
    """`faixas` e `corrigido` sao listas; repetidos e vazios somem."""
    junta = lambda textos: "; ".join(dict.fromkeys(t.strip() for t in textos if t and t.strip())) or None
    return {"id": id_, "cve": cve if RE_CVE.fullmatch(cve or "") else None, "faixa": junta(faixas),
            "situacao": _pior(situacoes), "corrigido_em": junta(corrigido), "cvss": cvss,
            "kev": None, "epss": None, "url": url, "fontes": [fonte]}


def _faixa_nvd(versao, m, criterio, exata_e_fim):
    """(faixa em texto, situacao) de um `cpeMatch`. `exata_e_fim`: a CPE `7.2.2` vale como `<= 7.2.2`."""
    limites = [f"{op} {m[campo]}" for campo, op in (
        ("versionStartIncluding", ">="), ("versionStartExcluding", ">"),
        ("versionEndIncluding", "<="), ("versionEndExcluding", "<")) if campo in m]
    if limites:
        faixa = ", ".join(limites)
        s = _pela_faixa(versao, faixa)
        return faixa, "passou" if s == "nao_afeta" and _passou_do_fim(_bruto(versao), faixa) else s
    exata, update = criterio[5].replace("\\", ""), criterio[6]
    if exata in ("*", "-"):
        return "sem limite de versão", "conferir"
    s = _pela_faixa(versao, exata)
    if exata_e_fim and s == "nao_afeta" and _passou_do_fim(_bruto(versao), exata):
        s = "passou"
    if update not in ("*", "-"):                       # rc, beta: outra compilacao da mesma versao
        return f"{exata} {update}", "conferir" if s == "afeta" else s
    return exata, s


def _nvd_cves(baixar, **busca):
    inicio = 0
    while True:
        d = _json(baixar, f"{URL_NVD}?" + urlencode(dict(busca, resultsPerPage=2000, startIndex=inicio), safe=":"))
        if not d["totalResults"]:
            raise ValueError("a NVD não devolveu nenhum aviso do produto")
        yield from (v["cve"] for v in d["vulnerabilities"])
        inicio += len(d["vulnerabilities"])
        if inicio >= d["totalResults"]:
            return
        if not d["vulnerabilities"]:
            raise ValueError("a NVD devolveu menos avisos do que anunciou")


def _cpes(nos):
    for no in nos:
        yield from no.get("cpeMatch", [])
        yield from _cpes(no.get("children", []))


def _aviso_nvd(fonte, c, faixas, situacoes, corrigido):
    metricas = [x for k in ("cvssMetricV31", "cvssMetricV30", "cvssMetricV40", "cvssMetricV2")
                for x in sorted(c["metrics"].get(k, []), key=lambda x: x["type"] != "Primary")]
    return _aviso(fonte, c["id"], c["id"], faixas, situacoes, corrigido,
                  metricas[0]["cvssData"]["baseScore"] if metricas else None,
                  f"https://nvd.nist.gov/vuln/detail/{c['id']}")


def _cpes_do_cve(c):
    return list(_cpes(no for conf in c.get("configurations", []) for no in conf.get("nodes", [])))


def _nvd(baixar, versao, avisos, cpe, exata_e_fim):
    # Consulta o produto inteiro e compara a versao aqui: com `<cpe>:<versao>` a NVD
    # deixou de devolver CVE que afetava a versao (medido em 2026-12-29).
    for c in _nvd_cves(baixar, virtualMatchString=cpe):
        faixas, plataforma = [], False
        for m in _cpes_do_cve(c):
            criterio = re.split(r"(?<!\\):", m["criteria"])
            if [x.lower() for x in criterio[2:5]] != cpe.split(":")[2:5]:
                continue
            if m["vulnerable"]:
                faixas.append((*_faixa_nvd(versao, m, criterio, exata_e_fim), m.get("versionEndExcluding")))
            else:
                plataforma = True
        if faixas:
            avisos.append(_aviso_nvd("NVD", c, [f for f, _, _ in faixas], [s for _, s, _ in faixas],
                                     [fim for _, s, fim in faixas if s == "afeta"]))
        elif not plataforma:
            avisos.append(_aviso_nvd("NVD", c, ["a NVD associa ao produto, sem dizer a versão"], ["conferir"], []))


def _nvd_nome(baixar, versao, avisos, palavra):
    """CVE que cita o produto e ainda nao tem CPE: a busca por CPE nao o devolve."""
    for c in _nvd_cves(baixar, keywordSearch=palavra):
        if not _cpes_do_cve(c) and c["vulnStatus"] != "Rejected":
            texto = next((d["value"] for d in c["descriptions"] if d["lang"] == "en"), "")
            faixa = "sem CPE na NVD: " + " ".join(texto.split())[:300]
            avisos.append(_aviso_nvd(NVD_NOME, c, [faixa], ["conferir"], []))


def _ghsa(baixar, versao, avisos, repo, pacote):
    achou = False
    url, vistas = f"https://api.github.com/repos/{repo}/security-advisories?per_page=100", set()
    while url:
        if url in vistas:
            raise ValueError("página repetida")
        vistas.add(url)
        conteudo, cabecalhos = _pedir(baixar, url)
        pagina = json.loads(conteudo)
        if not isinstance(pagina, list):
            raise ValueError("resposta não é lista de avisos")
        achou = achou or bool(pagina)
        for a in pagina:
            todas = a["vulnerabilities"] or [{}]       # aviso sem pacote conta como do produto
            nome = lambda v: ((v.get("package") or {}).get("name") or "").strip()
            vs = [v for v in todas if not nome(v) or re.search(pacote, nome(v))]
            if vs:
                pares = [(v.get("vulnerable_version_range"), v.get("patched_versions")) for v in vs]
                avisos.append(_aviso(f"GitHub {repo}", a["ghsa_id"], a["cve_id"], [f for f, _ in pares],
                                     [situacao(versao, *p) for p in pares], [c for _, c in pares],
                                     (a.get("cvss") or {}).get("score"),
                                     f"https://github.com/{repo}/security/advisories/{a['ghsa_id']}"))
        link = {k.lower(): v for k, v in cabecalhos.items()}.get("link", "")
        if len(pagina) >= 100 and not link:
            raise ValueError("página cheia sem indicar a próxima")
        proxima = re.search(r'<([^>]+)>\s*;[^,]*rel="?next(?![\w-])', link)
        url = proxima and proxima[1]
    if not achou:
        raise ValueError("o repositório não devolveu nenhum aviso")


def _situacao_csaf(versao, afetados, nao_afetados):
    # So a faixa: a regra do fim inclusivo depende da lista inteira de corrigidas, conferida abaixo.
    s = _pior([_pela_faixa(versao, f) for f in afetados] or ["nao_afeta"])
    if s != "nao_afeta":
        return s
    # Fora das faixas afetadas so vale `nao_afeta` se o aviso cita o ramo, ou se a versao e mais nova.
    ramos = [_ramo(_numeros(n)[0]) for f in afetados + nao_afetados for n in re.findall(NUM, f)]
    v = _ramo(_numeros(versao)[0])
    # `FortiOS-7.4.11` nao afetada: a 7.4.10, fora da faixa e antes dela, fica em duvida.
    corrigidas = [re.sub(r"(?i)^upcoming\s+", "", n) for n in nao_afetados if not RE_RAMO.fullmatch(n)]
    aviso = _bruto(versao), "; ".join(afetados), "; ".join(corrigidas)
    if _confirmam(*aviso) is False or _passou_do_fim(*aviso):
        return "conferir"
    return "nao_afeta" if ramos and (v in ramos or v > max(ramos)) else "conferir"


def _csaf(versao, avisos, d):
    id_ = d["document"]["tracking"]["id"]
    url = f"https://fortiguard.fortinet.com/psirt/{id_}"
    if not d.get("vulnerabilities"):                   # caso real: a lista de produtos so existe na pagina
        avisos.append(_aviso("Fortinet PSIRT", id_, None, ["o CSAF não lista produtos: ler a página"],
                             ["conferir"], [], None, url))
        return
    for v in d["vulnerabilities"]:
        citados = {k: [m[1] for m in (re.fullmatch(r"(?i)(?:Fortinet\s+)?FortiOS[/\s-]*(.*)", i) for i in ids) if m]
                   for k, ids in v["product_status"].items()}
        afetados, nao = citados.pop("known_affected", []), citados.pop("known_not_affected", [])
        abertos = [f for k, fs in citados.items() if k not in RESOLVIDOS for f in fs]     # em investigacao
        if afetados or nao:
            s = _situacao_csaf(versao, afetados, nao) if re.fullmatch(NUM, versao) else "conferir"
            if s == "nao_afeta" and any(situacao(versao, f) != "nao_afeta" for f in abertos):
                s = "conferir"
        elif any(citados.values()):
            s = "conferir"
        else:
            continue
        notas = [x["cvss_v3"]["baseScore"] for x in v.get("scores", []) if "cvss_v3" in x]
        avisos.append(_aviso("Fortinet PSIRT", id_, v.get("cve"), afetados or ["nenhuma versão listada como afetada"],
                             [s], [re.sub(r"\s+", " ", n) for n in nao if "all versions" not in n],
                             max(notas, default=None), url))


def _fortinet(baixar, versao, avisos):
    itens = list(ET.fromstring(_pedir(baixar, URL_RSS)[0]).iter("item"))
    if not itens:
        raise ValueError("RSS sem avisos")

    def ler(item):
        try:
            return _json(baixar, item.findtext(CSAF_LINK).strip())
        except FALHAS as e:
            return e
    falhas = 0
    with ThreadPoolExecutor(8) as grupo:
        for d in grupo.map(ler, itens):
            try:
                if isinstance(d, Exception):
                    raise d
                _csaf(versao, avisos, d)
            except FALHAS:
                falhas += 1
    if falhas:
        raise ValueError(f"{falhas} de {len(itens)} avisos do RSS não foram lidos")


def _osv_paginas(baixar, consulta):
    vulns, token, vistos = [], None, set()
    while True:
        d = _json(baixar, URL_OSV, dict(consulta, page_token=token) if token else consulta)
        vulns += d.get("vulns", [])
        token = d.get("next_page_token")
        if not token:
            return vulns
        if token in vistos:
            raise ValueError("página repetida")
        vistos.add(token)


def _osv(baixar, versao, avisos, ecossistema, nome):
    # A OSV responde a `latest` e a `4.17.x` como se fossem versao.
    if not re.match(r"\d", versao) or RE_CURINGA.search(versao):
        raise ValueError("não é uma versão exata: informar a versão instalada")
    pacote = {"package": {"ecosystem": ecossistema, "name": nome}}
    vulns = _osv_paginas(baixar, dict(pacote, version=versao))
    if not vulns and not _osv_paginas(baixar, pacote):
        # Nome errado, ou de pacote binario (libssl3 em vez de openssl), tambem devolve vazio.
        raise ValueError("a OSV não tem aviso deste pacote em versão alguma: "
                         "conferir o nome (use o do pacote fonte)")
    for v in vulns:
        corrigido = [e["fixed"] for a in v.get("affected", []) for r in a.get("ranges", []) for e in r["events"]
                     if "fixed" in e and r["type"] != "GIT" and a["package"]["name"] == nome
                     and a["package"]["ecosystem"].startswith(ecossistema)]
        # Distro poe o CVE em `upstream`; linguagem, em `aliases`.
        cves = [c for c in [v["id"], *(v.get("aliases") or []), *(v.get("upstream") or [])] if RE_CVE.fullmatch(c)]
        for cve in dict.fromkeys(cves or [None]):
            avisos.append(_aviso("OSV", v["id"], cve, ["versão filtrada pela OSV"], ["afeta"], corrigido, None,
                                 f"https://osv.dev/vulnerability/{v['id']}"))


# --- Fontes que enriquecem -------------------------------------------------

def _suporte(baixar, versao, url):
    ramos = [r for r in _json(baixar, url)["result"]["releases"] if f"{versao}.".startswith(r["name"] + ".")]
    if not ramos:
        return {"ultima": None, "fim_de_suporte": None}
    r = max(ramos, key=lambda r: len(r["name"]))
    return {"ultima": (r.get("latest") or {}).get("name"), "fim_de_suporte": r.get("eolFrom")}


def _kev(baixar, avisos):
    conhecidos = {v["cveID"] for v in _json(baixar, URL_KEV)["vulnerabilities"]}
    if not conhecidos:
        raise ValueError("catálogo vazio")
    for a in avisos:
        a["kev"] = a["cve"] in conhecidos


def _epss(baixar, avisos):
    cves = sorted({a["cve"] for a in avisos})
    for i in range(0, len(cves), 100):                 # a resposta traz ate 100
        d = _json(baixar, f"{URL_EPSS}?" + urlencode({"cve": ",".join(cves[i:i + 100])}, safe=","))
        notas = {x["cve"]: float(x["epss"]) for x in d["data"]}
        for a in avisos:
            a["epss"] = notas.get(a["cve"], a["epss"])


# --- Montagem --------------------------------------------------------------

def _tentar(fontes, nome, url, nota, funcao, *args):
    """Roda a fonte e registra o estado dela; devolve o resultado, ou None se falhou."""
    f = {"nome": nome, "url": url, "estado": "ok", "nota": nota}
    fontes.append(f)
    try:
        return funcao(*args)
    except FALHAS as e:
        f["estado"] = "falhou"
        f["nota"] = "; ".join(x for x in (nota, f"{type(e).__name__}: {e}"[:200]) if x)


def _fundir(avisos):
    """Uma linha por CVE (ou por id, sem CVE). Fontes que se contradizem: `conferir`.

    `nao_afeta` que so a NVD tem fica fora: e o historico do produto, centenas de linhas.
    """
    grupos = {}
    for a in avisos:
        grupos.setdefault(a["cve"] or a["id"], []).append(a)
    saida = []
    for grupo in grupos.values():
        # CVE sem CPE e falta de dado: se outra fonte avaliou o mesmo CVE, vale a avaliacao dela.
        grupo = [a for a in grupo if a["fontes"] != [NVD_NOME]] or grupo
        por_fonte = {}
        for a in grupo:
            por_fonte.setdefault(a["fontes"][0], []).append(a)
        r = dict(grupo[0], fontes=list(por_fonte))     # a do fabricante vem antes da NVD
        por_situacao = {_pior([a["situacao"] for a in g]) for g in por_fonte.values()}
        por_situacao = por_situacao - {"passou"} or {"conferir"}      # o fabricante, se avaliou, vence
        r["situacao"] = "conferir" if {"afeta", "nao_afeta"} <= por_situacao else _pior(por_situacao)
        if r["situacao"] == "nao_afeta" and r["fontes"] == ["NVD"]:
            continue
        for campo in ("corrigido_em", "cvss"):
            r[campo] = next((a[campo] for a in grupo if a[campo] is not None), None)
        if len({a["faixa"] for a in grupo}) > 1:
            r["faixa"] = " | ".join(f"{a['fontes'][0]}: {a['faixa']}" for a in grupo)
        saida.append(r)
    return sorted(saida, key=lambda a: GRAVIDADE.index(a["situacao"]))


def _veredito(fontes, avisos):
    situacoes = {a["situacao"] for a in avisos}
    if "afeta" in situacoes:
        return "VULNERÁVEL"
    if "conferir" in situacoes or any(f["estado"] != "ok" and f["nome"] not in ENRIQUECEM for f in fontes):
        return "INCONCLUSIVO"
    return "NENHUM AVISO ENCONTRADO"


def _consultar(baixar, produto, versao, detectam, manuais=(), endoflife=None, lida=None, observacoes=()):
    """`detectam`: [(nome, url, nota, funcao, *args)], do fabricante para a NVD.

    `lida` e a versao comparada, se diferir da informada; `observacoes`, as duvidas sobre ela.
    """
    lida = lida or versao
    def rodar(fonte):
        fontes, avisos = [], []
        nome, url, nota, funcao, *args = fonte
        _tentar(fontes, nome, url, nota, funcao, baixar, lida, avisos, *args)
        return fontes, avisos
    fontes, avisos = [], []
    with ThreadPoolExecutor(8) as grupo:
        for f, a in grupo.map(rodar, detectam):
            fontes += f
            avisos += a
    avisos = _fundir(avisos)
    fontes += [{"nome": n, "url": u, "estado": "manual", "nota": nota} for n, u, nota in manuais]
    com_cve = [a for a in avisos if a["cve"]]
    if com_cve:
        _tentar(fontes, "CISA KEV", URL_KEV, None, _kev, baixar, com_cve)
        _tentar(fontes, "FIRST EPSS", URL_EPSS, None, _epss, baixar, com_cve)
    suporte = None
    if endoflife:
        url = f"https://endoflife.date/api/v1/products/{endoflife}"
        suporte = _tentar(fontes, "endoflife.date", url, None, _suporte, baixar, lida, url)
    veredito = _veredito(fontes, avisos)
    if observacoes and veredito == "NENHUM AVISO ENCONTRADO":
        veredito = "INCONCLUSIVO"
    return {"produto": produto, "versao": versao,
            "consultado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "observacoes": list(observacoes),
            "suporte": suporte or {"ultima": None, "fim_de_suporte": None},
            "fontes": fontes, "avisos": avisos, "veredito": veredito}


def consultar_produto(chave, versao, baixar):
    p = PRODUTOS[chave]
    detectam, manuais = [], []
    if p.get("fabricante") == "fortinet":
        detectam.append(("Fortinet PSIRT", URL_RSS, NOTA_RSS, _fortinet))
        manuais.append(("Fortinet PSIRT, avisos fora do RSS", p["url_fabricante"],
                        "o RSS é uma janela e a NVD está parcial: filtrar por FortiOS na página"))
    elif p.get("fabricante") == "manual":
        manuais.append(("fabricante", p["url_fabricante"], "ler a página e dizer o que encontrou"))
    detectam += [(f"GitHub {g['repo']}", f"https://github.com/{g['repo']}/security/advisories", None,
                  _ghsa, g["repo"], g["pacote"]) for g in p.get("ghsa", [])]
    if "cpe" in p:
        # Sem fonte `manual`, o produto conclui sozinho: a CPE exata nao pode sumir. Nos outros, seria so ruido.
        detectam.append(("NVD", URL_NVD, "enriquecimento parcial desde 2026-04-15: CVE sem CPE não aparece aqui",
                         _nvd, p["cpe"], "fabricante" not in p))
    if "palavra" in p:
        detectam.append((NVD_NOME, URL_NVD, "CVE que cita o produto e está sem CPE: conferir pela descrição",
                         _nvd_nome, p["palavra"]))
    lida, observacoes = versao, []
    if not re.fullmatch(NUM, versao):
        observacoes.append("versão com sufixo não numérico: o script não compara")
    elif (falta := p.get("partes", 0) - len(versao.split("."))) > 0:
        lida = versao + ".0" * falta
        observacoes.append(f"versão incompleta: {versao} foi lida como {lida}; informar a versão completa")
    return _consultar(baixar, chave, versao, detectam, manuais, p["endoflife"], lida, observacoes)


def consultar_pacote(ecossistema, nome, versao, baixar):
    lida, observacoes = re.sub(r"^v(?=\d)", "", versao), []
    if lida != versao:                                 # em distro, a OSV ordena `v5.2.0` acima de toda versao
        observacoes.append(f"versão {versao} foi consultada como {lida}, sem o `v`: informar assim")
    return _consultar(baixar, f"{ecossistema}/{nome}", versao, [("OSV", URL_OSV, None, _osv, ecossistema, nome)],
                      lida=lida, observacoes=observacoes)


def main(argv, baixar=baixar):
    ap = argparse.ArgumentParser(prog="consultar.py")
    modos = ap.add_subparsers(dest="modo", required=True)
    for modo, campos in (("produto", ("chave", "versao")), ("pacote", ("ecossistema", "nome", "versao"))):
        sub = modos.add_parser(modo)
        for campo in campos:
            sub.add_argument(campo)
    a = ap.parse_args(argv)
    if any(not v.strip() for v in vars(a).values()):
        ap.error("argumento vazio")
    if a.modo == "produto":
        if a.chave not in PRODUTOS:
            ap.error(f"produto desconhecido: {a.chave}. Chaves: {', '.join(PRODUTOS)}")
        saida = consultar_produto(a.chave, a.versao, baixar)
    else:
        saida = consultar_pacote(a.ecossistema, a.nome, a.versao, baixar)
    print(json.dumps(saida, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
