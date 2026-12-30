import contextlib
import email.message
import io
import json
import re
import socket
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlsplit

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "skills" / "fontes-cve" / "scripts"))
import consultar  # noqa: E402
from consultar import consultar_pacote, consultar_produto, situacao  # noqa: E402

DADOS = Path(__file__).resolve().parent / "dados_cve"
GRAYLOG = "Graylog2/graylog2-server"


def nvd(*cves):
    return {"totalResults": len(cves), "vulnerabilities": [{"cve": c} for c in cves]}


def cve_nvd(criterio, id_="CVE-2026-0001", **limites):
    m = {"vulnerable": True, "criteria": criterio + ":*:*:*:*:*:*", **limites}
    return {"id": id_, "metrics": {}, "configurations": [{"nodes": [{"cpeMatch": [m]}]}]}


# Resposta vazia do produto inteiro é falha: "nada afeta" é ter avisos, e nenhum casar.
OUTRO = nvd(cve_nvd("cpe:2.3:a:outro:outro:1.0:*"))


def ler(nome):
    return json.loads((DADOS / nome).read_text(encoding="utf-8"))


def rede_proibida(*a, **kw):
    raise AssertionError("rede no teste")


class Fontes:
    """`baixar` falso: responde com os dados gravados e registra as chamadas.

    `troca` põe outra resposta (ou exceção) na fonte: chave = trecho da URL.
    """

    def __init__(self, **troca):
        self.troca = {k.replace("__", "/"): v for k, v in troca.items()}
        self.chamadas = []

    def __call__(self, url, corpo=None):
        self.chamadas.append((url, corpo))
        for trecho, resposta in self.troca.items():
            if trecho in url:
                if callable(resposta):
                    resposta = resposta(url, corpo)
                break
        else:
            resposta = self.gravada(url)
        if isinstance(resposta, Exception):
            raise resposta
        cabecalhos = {}
        if isinstance(resposta, tuple):
            resposta, cabecalhos = resposta
        if not isinstance(resposta, bytes):
            resposta = json.dumps(resposta).encode()
        return resposta, cabecalhos

    @staticmethod
    def gravada(url):
        p = urlsplit(url)
        if p.netloc == "services.nvd.nist.gov":
            q = parse_qs(p.query)
            if "keywordSearch" in q:
                return OUTRO
            cpe = q["virtualMatchString"][0]
            produto = cpe.rsplit(":", 1)[1]
            if produto in ("fortios", "graylog"):
                return ler(f"nvd_{produto}.json")
            return nvd(cve_nvd(cpe + ":0.1:*"))
        if p.netloc == "api.github.com":
            nome = {f"/repos/{GRAYLOG}/security-advisories": "ghsa_graylog.json",
                    "/repos/opensearch-project/OpenSearch/security-advisories": "ghsa_opensearch.json",
                    "/repos/opensearch-project/security/security-advisories": "ghsa_opensearch_security.json"}
            return ler(nome[p.path]) if p.path in nome else [aviso_ghsa("< 0.1")]
        if p.netloc == "endoflife.date":
            return ler(f"eol_{p.path.rsplit('/', 1)[1]}.json")
        if p.path.endswith("/rss/ir.xml"):
            return (DADOS / "fortinet_rss.xml").read_bytes()
        if p.netloc == "filestore.fortinet.com":
            return ler("csaf_" + re.search(r"fg-ir-\d+-\d+\.json$", p.path)[0])
        nome = {"www.cisa.gov": "kev.json", "api.first.org": "epss.json", "api.osv.dev": "osv_openssl.json"}
        return ler(nome[p.netloc])


def aviso_ghsa(faixa, corrigido=None, pacote="Graylog Server", id_="GHSA-aaaa-bbbb-cccc", cve=None):
    return {"ghsa_id": id_, "cve_id": cve, "cvss": None, "vulnerabilities": [
        {"package": {"ecosystem": "", "name": pacote}, "vulnerable_version_range": faixa,
         "patched_versions": corrigido}]}


def por_id(saida):
    return {a["id"]: a for a in saida["avisos"]}


def estados(saida):
    return {f["nome"]: f["estado"] for f in saida["fontes"]}


class SemRede(unittest.TestCase):
    def setUp(self):
        for alvo in ("socket", "getaddrinfo"):
            p = mock.patch.object(socket, alvo, rede_proibida)
            p.start()
            self.addCleanup(p.stop)


class TestSituacao(SemRede):
    def test_faixa_por_ramo(self):
        f = "< 7.1.12, < 7.2.2"
        for v, esperado in (("7.2.0", "afeta"), ("7.2.2", "nao_afeta"), ("7.1.11", "afeta"),
                            ("7.1.12", "nao_afeta"), ("6.3.0", "afeta"), ("7.3.0", "nao_afeta")):
            self.assertEqual(situacao(v, f), esperado, v)

    def test_faixas_reais(self):
        for v, f, esperado in (
            ("2.19.5", ">= 2.19.4, <= 2.19.6", "afeta"), ("2.19.6", ">= 2.19.4.0, <= 2.19.6.0", "afeta"),
            ("2.19.7", ">= 2.19.4, < 2.19.7", "nao_afeta"), ("2.3.0", "<1.3.7; <2.4.0", "conferir"),
            ("2.4.0", "<1.3.7; <2.4.0", "nao_afeta"),
            ("3.1.0", "2.18.0–2.19.3,3.0.0–3.2.0", "afeta"), ("7.1.2", "7.1.0 - 7.1.3", "afeta"),
            ("8.0.3", ">=8.0.0|<=8.0.3", "afeta"), ("7.4.3", "7.4 all versions", "afeta"),
            ("7.0.20", "< 6.3.15, < 7.1.7", "conferir"),
            ("2.19.2", "< 2.19.3", "afeta"), ("3.0.0", "< 2.19.3", "nao_afeta"), ("5.1.0", "<= 5.1.0", "afeta"),
            ("6.1.1", "6.1.0, 6.1.1", "afeta"), ("6.2.0", "6.1.0, 6.1.1", "nao_afeta"),
            ("7.1.0-rc1", "< 7.1.2", "conferir"), ("7.1.0", None, "conferir"), ("7.1.0", "ver nota", "conferir"),
        ):
            self.assertEqual(situacao(v, f), esperado, (v, f))

    def test_so_limite_inferior_usa_corrigido(self):
        for v, corrigido, esperado in (
            ("6.2.9", "7.0.5, 7.1.2", "nao_afeta"), ("7.0.4", "7.0.5, 7.1.2", "afeta"),
            ("7.0.5", "7.0.5, 7.1.2", "nao_afeta"), ("7.2.0", "7.0.5, 7.1.2", "nao_afeta"),
            ("6.3.0", None, "afeta"), ("6.3.0", "ver nota", "conferir"),
        ):
            self.assertEqual(situacao(v, ">= 6.3.0", corrigido), esperado, (v, corrigido))

    def test_formatos_reais_do_graylog(self):
        for faixa, corrigido in ((">=6.2.0", "6.2.4, 6.3.0-rc.2"), (">= 1.0 (?)", "5.1.3, 5.0.9"),
                                 (">= 6.1.0", ">= 6.1.9")):
            self.assertEqual(situacao("7.3.0", faixa, corrigido), "nao_afeta", faixa)
        self.assertEqual(situacao("6.3.0", ">=6.2.0", "6.2.4, 6.3.0-rc.2"), "conferir")

    def test_fora_da_gramatica_e_conferir(self):
        for v, f in (
            ("7.1.2", "7.1.0-7.1.3"), ("7.0.0", "< 7.1.2, ver nota"), ("7.0.0", ""), ("7.0.0", " , "),
            ("7.0.0", ">= 7.1.0, < 7.0.9"),              # par invertido
            ("7.2.0", "7.1.3 - 7.1.0"), ("7.1.1", "7.1.3 - 7.1.0"),
            ("9.0.0", "< 6.3, < 7.1.9, >= 8.0, < 8.1"),  # par mais dois limites soltos
            ("9.0.0", "< 6.3, 7.1.0"), ("7.0.0", ">= 6.0, >= 7.0"),
            ("7.1.3", "< 7.1.2, < 7.1.9"),               # dois limites do mesmo ramo que discordam
            ("6.3.0", "<= 6.3.0-rc.2"), ("6.3.0", ">= 6.3.0-rc.2, < 6.4.0"),
            ("v7.4.3", "< 7.5"), ("", "< 7.5"),
        ):
            self.assertEqual(situacao(v, f), "conferir", (v, f))

    def test_ramo_com_x_e_par_por_espaco(self):
        for v, f, esperado in (
            ("2.0.1", "2.0.x", "afeta"), ("2.1.0", "2.0.x", "nao_afeta"),
            ("2.19.5", "< 2.19.6, >= 3.0.0 < 3.7.0", "afeta"), ("2.19.6", "< 2.19.6, >= 3.0.0 < 3.7.0", "nao_afeta"),
            ("3.6.9", "< 2.19.6, >= 3.0.0 < 3.7.0", "afeta"), ("3.10.0", "< 2.19.6, >= 3.0.0 < 3.7.0", "nao_afeta"),
        ):
            self.assertEqual(situacao(v, f), esperado, (v, f))

    def test_faixa_e_corrigido_que_se_contradizem(self):
        for v, f, corrigido, esperado in (
            ("2.19.6", "< 2.19.6", "2.19.7", "conferir"), ("7.1.3", "<= 7.1.0", "7.1.5", "conferir"),
            ("7.1.3", "<= 7.0.12", "7.0.13, 7.1.5", "conferir"), ("7.1.5", "<= 7.1.0", "7.1.5", "nao_afeta"),
            ("2.19.3", ">= 2.19.4, <= 2.19.6", "2.19.7", "nao_afeta"),   # antes do início da faixa
            ("7.0.0", ">= 6.3.0", "6.2.4", "conferir"),                  # corrigida antes do início
        ):
            self.assertEqual(situacao(v, f, corrigido), esperado, (v, f, corrigido))

    def confere(self, *casos):
        for v, f, corrigido, esperado in casos:
            self.assertEqual(situacao(v, f, corrigido), esperado, (v, f, corrigido))

    def test_r2_1_corrigida_so_em_ramo_mais_novo(self):
        self.confere(
            ("7.1.9", "<= 7.1.8", "7.2.0", "conferir"), ("3.6.0", "<= 3.5.0", "3.7.0", "conferir"),
            ("7.2.0", "<= 7.1.8", "7.2.0", "nao_afeta"),
            ("7.1.9", "<= 7.1.8", "7.1.9, 7.2.4", "nao_afeta"),          # há corrigida no ramo dela
            ("2.19.9", ">= 3.0.0, < 3.10.0", "3.10.0", "nao_afeta"),     # antes do início da faixa
            ("7.5.1", "7.4 all versions", "7.6.0", "conferir"),
            ("6.1.2", "6.1.0, 6.1.1", "6.2.0", "conferir"))

    def test_r2_2_corrigida_ilegivel(self):
        self.confere(
            ("7.1.3", "<= 7.1.0", "7.1.5 or later", "conferir"), ("7.1.3", "<= 7.1.0", "v7.1.5", "conferir"),
            ("7.1.3", "<= 7.1.0", "7.1.2, ver nota", "conferir"), ("7.1.3", "<= 7.1.0", None, "conferir"),
            ("6.2.9", ">= 6.3.0", "ver nota", "nao_afeta"))              # antes do início da faixa

    def test_r2_3_limite_que_nao_cobre_o_proprio_ramo(self):
        self.confere(
            ("7.1.5", "< 7.1.0, < 7.2.0", None, "conferir"),
            ("7.1.5", "< 7.1.3, < 7.2.0", None, "conferir"), ("7.9.5", "< 7.9.3, < 8.0.0", None, "conferir"),
            ("7.1.5", "<= 7.1.0, <= 7.2.0", None, "conferir"), ("2.3.4", "< 2.3.0, < 2.5.2", None, "conferir"),
            ("1.3.8", "<1.3.7; <2.4.0", None, "nao_afeta"),              # 2.4.0 fala da 2.0 à 2.3
            ("7.2.0", "< 7.1.0, < 7.2.0", None, "nao_afeta"),
            ("6.2.5", ">= 6.0.0", "6.2.4, 6.3.0", "nao_afeta"))          # corrigida em 6.3.0 é o ramo novo

    def test_r2_6_limite_isolado_acima_do_inicio_do_par(self):
        self.confere(
            ("7.1.12", ">= 7.0.0, < 7.1.12, < 7.2.2", None, "conferir"),
            ("6.5.0", ">= 7.0.0, < 7.1.12, < 7.2.2", None, "conferir"),
            ("7.0.5", ">= 7.0.0, < 7.1.12, < 7.2.2", None, "afeta"),     # dentro do par
            ("7.3.0", ">= 7.0.0, < 7.1.12, < 7.2.2", None, "nao_afeta"),
            ("2.19.5", "< 2.19.6, >= 3.0.0 < 3.7.0", None, "afeta"))

    def test_r2_faixa_vazia(self):
        self.confere(
            ("7.1.0", ">= 7.1.0, < 7.1.0", None, "conferir"), ("7.1.0", "> 7.1.0, <= 7.1.0", None, "conferir"),
            ("7.1.0", ">= 7.1.0, <= 7.1.0", None, "afeta"),
            ("7.1.0", "< 0", None, "conferir"), ("7.1.0", "0", None, "conferir"), ("7.1.0", "<= 0.0.0", None, "conferir"))

    def test_r3_1_versao_corrigida_conclui(self):
        self.confere(
            ("7.1.3", "< 7.1.3, < 7.2.0", "7.1.3, 7.2.0", "nao_afeta"),
            ("7.2.2", "< 7.2.2, < 8.0.0", "7.2.2, 8.0.0", "nao_afeta"),
            ("6.3.0", "< 6.3.0, < 7.0.0", "6.3.0, 7.0.0", "nao_afeta"),
            ("7.1.4", "< 7.1.3, < 7.2.0", "7.1.3, 7.1.5, 7.2.0", "conferir"),    # há maior no ramo
            ("7.1.5", "< 7.1.3, < 7.2.0", "7.2.0", "conferir"),                  # nenhuma no ramo
            ("7.1.5", "< 7.1.3, < 7.2.0", "7.1.3, ver nota", "conferir"))

    def test_r3_1_corrigida_ilegivel_abaixo_da_versao(self):
        self.confere(
            ("7.3.0", "<= 5.1.0", "5.1.3 or later", "nao_afeta"), ("7.3.0", "<= 5.1.0", "v5.1.3", "nao_afeta"),
            ("5.1.3", "<= 5.1.0", "v5.1.3", "conferir"), ("7.3.0", "<= 5.1.0", "ver nota", "conferir"),
            ("7.3.0", "<= 5.1.0", "5.1.3, ver nota", "conferir"), ("7.3.0", "<= 5.1.0", "v5.1.3, 7.4.0", "conferir"),
            ("7.1.3", "<= 7.1.0", "7.1 build novo", "conferir"))                 # 7.1 pode ser o ramo inteiro

    def test_r3_2_corrigida_de_par_que_comeca_depois(self):
        f = ">= 6.0.0, < 6.3.5, >= 7.1.0, < 7.1.5"
        self.confere(
            ("7.0.20", f, "6.3.5, 7.1.5", "nao_afeta"), ("7.1.3", f, "6.3.5, 7.1.5", "afeta"),
            ("2.5.0", ">= 2.0, < 2.4.0, >= 3.0, < 3.1.0", "2.4.0, 3.1.0", "nao_afeta"),
            ("7.0.20", f, "7.1.5", "conferir"),                  # falta a corrigida do par que já acabou
            ("7.0.20", f, "6.3.5, 7.0.25, 7.1.5", "conferir"), ("7.0.20", f, "6.3.5, 7.2.0", "conferir"))

    def test_r4_corrigida_antiga_nao_fecha_faixa_que_acabou(self):
        f = ">= 6.0.0, <= 6.0.9, >= 6.1.0, <= 6.1.8, >= 7.0.0, < 7.0.4"
        g = "< 1.3.7, >= 2.0.0 <= 2.19.5, >= 3.0.0 < 3.7.0"
        self.confere(
            ("6.1.9", f, "6.0.10, 7.0.4", "conferir"), ("6.2.0", f, "6.0.10, 7.0.4", "conferir"),
            ("6.1.9", ">= 6.0.0, <= 6.1.8, >= 7.0.0, < 7.0.4", "6.0.10, 7.0.4", "conferir"),
            ("2.19.6", g, "1.3.7, 3.7.0", "conferir"),
            ("6.1.8", f, "6.0.10, 7.0.4", "afeta"), ("6.0.10", f, "6.0.10, 7.0.4", "nao_afeta"),
            ("6.1.9", f, "6.0.10, 6.1.9, 7.0.4", "nao_afeta"), ("6.2.0", f, "6.0.10, 6.1.9, 7.0.4", "nao_afeta"),
            ("2.19.6", g, "1.3.7, 2.19.6, 3.7.0", "nao_afeta"), ("1.3.7", g, "1.3.7, 3.7.0", "nao_afeta"),
            ("6.1.9", "<= 6.1.8", "6.1.8", "conferir"))          # corrigida igual ao fim inclusivo

    def test_r4_corrigida_do_ramo_abaixo_do_limite(self):
        self.confere(
            ("7.1.5", "<= 7.1.3, <= 7.2.0", "7.1.1, 7.2.1", "conferir"),
            ("7.1.5", "<= 7.1.3", "7.1.1", "conferir"),
            ("7.1.5", "<= 7.1.3, <= 7.2.0", "7.1.4, 7.2.1", "nao_afeta"))

    def test_r4_corrigida_maior_que_a_versao(self):
        self.confere(
            ("6.2.0", "6.1.8, 7.0.3", "6.1.9, 7.0.4", "conferir"),       # versão exata não diz onde o trecho começa
            ("7.0.2", "6.1.8, 7.0.3", "6.1.9, 7.0.4", "conferir"),
            ("6.2.0", "6.1.8, 7.0.x", "6.1.9, 7.1.0", "nao_afeta"),      # 7.1.0 fecha o ramo 7.0, que vem depois
            ("6.2.0", "6.1.8, 7.0.3", "6.1.9, 7.0.4, 7.2.0", "conferir"),
            ("7.1.0", ">= 7.1.2, < 7.1.5", "7.1.5", "nao_afeta"),
            ("7.1.0", ">= 7.1.2, < 7.1.5", "7.1.3", "conferir"))         # corrigida dentro do trecho que ela fecharia

    def test_r5_lista_ilegivel_tambem_precisa_estar_no_vao(self):
        self.confere(
            ("6.1.9", "<= 6.1.8", "v6.0.10", "conferir"), ("6.1.9", "<= 6.1.8", "6.0.10 or later", "conferir"),
            ("6.2.0", ">= 6.0.0, <= 6.1.8", "v6.0.10", "conferir"),
            ("6.2.0", "<= 6.1.9", "v6.1.9", "conferir"),                 # igual ao fim inclusivo
            ("6.2.0", "<= 6.1.8", "v6.1.9", "nao_afeta"), ("6.2.0", "< 6.1.9", "v6.1.9", "nao_afeta"),
            ("7.3.0", "<= 5.1.0", "5.1.3 or later", "nao_afeta"), ("7.3.0", "<= 5.1.0", "v5.1.3", "nao_afeta"))

    def test_fim_inclusivo_sem_corrigida(self):
        for faixa in ("<= 7.2.2", "7.2.0 - 7.2.2", "7.2.2", "= 7.2.2", ">= 7.2.0, <= 7.2.2", "7.2.1, 7.2.2"):
            for corrigido in (None, "", " , "):
                self.confere(("7.2.3", faixa, corrigido, "conferir"), ("7.2.2", faixa, corrigido, "afeta"),
                             ("7.3.0", faixa, corrigido, "nao_afeta"), ("8.0.0", faixa, corrigido, "nao_afeta"))
            self.confere(("7.2.3", faixa, "7.2.3", "nao_afeta"))
        self.confere(
            ("7.2.3", "< 7.2.3", None, "nao_afeta"),                     # fim exclusivo diz qual é a primeira boa
            ("7.1.9", "<= 7.1.8, <= 7.2.2", None, "conferir"),
            ("7.1.9", ">= 7.1.0, <= 7.1.8, >= 7.2.0, < 7.2.3", None, "conferir"),
            ("7.2.3", ">= 7.1.0, <= 7.1.8, >= 7.2.0, < 7.2.3", None, "nao_afeta"),
            ("7.0.1", "<= 7.0.0", None, "conferir"), ("7.2.0", ">= 7.2.1, <= 7.2.2", None, "nao_afeta"),
            # PostgreSQL: a partir da 10 o ramo é o primeiro número; antes, os dois primeiros.
            ("16.4", "<= 16.3", None, "conferir"), ("17.0", "<= 16.3", None, "nao_afeta"),
            ("9.6.24", "<= 9.6.23", None, "conferir"), ("9.6.24", "<= 9.5.3", None, "nao_afeta"))

    def test_versao_exata_com_corrigida_ilegivel(self):
        self.confere(
            ("7.0.2", "7.0.3", "v7.0.4", "conferir"), ("7.0.2", "7.0.3", "7.0.4 or later", "conferir"),
            ("7.0.2", "7.0.3", "7.0.4", "conferir"), ("6.3.0", "7.0.3", "v7.0.4", "nao_afeta"),
            ("7.0.2", ">= 7.0.3, < 7.0.9", "v7.0.9", "nao_afeta"))       # a faixa diz onde começa

    def test_limite_com_menos_partes(self):
        for v, f, esperado in (
            ("7.4.3", "<= 7.4", "conferir"), ("7.4.3", "7.4", "conferir"), ("7.4.3", "= 7.4", "conferir"),
            ("7.4.3", ">= 7.0, <= 7.4", "conferir"), ("7.4.3", "7.0 - 7.4", "conferir"),
            ("7.1.5", "< 7.1, < 7.2.2", "conferir"), ("7.1.5", "< 6, < 7", "conferir"),
            ("7.4.3", "< 7.4", "nao_afeta"), ("7.4.3", ">= 7.4, < 7.5", "afeta"), ("7.5.1", "<= 7.4", "nao_afeta"),
            ("7.3.1", "<= 7.4", "afeta"),
        ):
            self.assertEqual(situacao(v, f), esperado, (v, f))
        self.assertEqual(situacao("7.1.5", ">= 6.0", "7.0.5, 7.1"), "conferir")

    def test_varios_pares_e_ramo_por_texto(self):
        f = ">= 2.0.0, < 2.4.0, >= 3.0.0, < 3.1.0"
        for v, esperado in (("2.1.0", "afeta"), ("2.4.0", "nao_afeta"), ("3.0.5", "afeta"), ("3.1.0", "nao_afeta")):
            self.assertEqual(situacao(v, f), esperado, v)
        self.assertEqual(situacao("7.40.1", "7.4 all versions"), "nao_afeta")
        self.assertEqual(situacao("7.10.0", "< 7.9.0"), "nao_afeta")   # número, não texto
        self.assertEqual(situacao("5.0", "> 5.0"), "nao_afeta")
        self.assertEqual(situacao("5.1", "= 5.1"), "afeta")


class TestProduto(SemRede):
    def graylog(self, versao, **troca):
        self.fontes = Fontes(**troca)
        return consultar_produto("graylog", versao, self.fontes)

    def test_fonte_fora_do_ar(self):
        s = self.graylog("7.3.0", nvd=OSError("fora"))
        self.assertEqual(estados(s)["NVD"], "falhou")
        self.assertEqual(s["veredito"], "INCONCLUSIVO")
        s = self.graylog("7.3.0", **{"api.github.com": OSError("HTTP 403")})
        self.assertEqual(s["veredito"], "INCONCLUSIVO")

    def test_resposta_com_forma_errada_e_falha(self):
        for ruim in (b"<html>manutencao</html>", b"", {"message": "erro"}, [1], None,
                     {"totalResults": 5, "vulnerabilities": []}):
            s = self.graylog("7.3.0", nvd=lambda u, c, r=ruim: r)
            self.assertEqual((estados(s)["NVD"], s["veredito"]), ("falhou", "INCONCLUSIVO"), ruim)
        for ruim in (b"", {"message": "erro"}, [1]):
            s = self.graylog("7.3.0", **{"api.github.com": lambda u, c, r=ruim: r})
            self.assertEqual(s["veredito"], "INCONCLUSIVO", ruim)

    def test_vulneravel_vence_fonte_fora(self):
        s = self.graylog("7.2.0", nvd=OSError("fora"))
        self.assertEqual(s["veredito"], "VULNERÁVEL")
        self.assertEqual(estados(s)["NVD"], "falhou")

    def test_nvd_plataforma_nao_conta(self):
        s = consultar_produto("fortios", "7.4.3", Fontes())
        avisos = por_id(s)
        self.assertNotIn("CVE-2005-4570", avisos)
        self.assertEqual(avisos["CVE-2025-68686"]["situacao"], "afeta")
        self.assertEqual(avisos["CVE-2025-68686"]["corrigido_em"], "7.4.7")
        self.assertNotIn("CVE-2024-26007", avisos)            # só 7.4.1, e só na NVD
        self.assertEqual(s["veredito"], "VULNERÁVEL")

    def test_nvd_plataforma_na_versao_consultada_nao_conta(self):
        c = cve_nvd("cpe:2.3:a:graylog:graylog:7.3.0:*")
        c["configurations"][0]["nodes"][0]["cpeMatch"][0]["vulnerable"] = False
        s = self.graylog("7.3.0", virtualMatch=nvd(c))
        self.assertNotIn(c["id"], por_id(s))
        self.assertEqual(s["veredito"], "NENHUM AVISO ENCONTRADO")

    def test_nvd_consulta_o_produto_inteiro(self):
        # o filtro por versão da NVD perdeu CVE em 2026-12-29: a versão se compara aqui
        self.graylog("6.0.5")
        consultas = [parse_qs(urlsplit(u).query) for u, _ in self.fontes.chamadas if "virtualMatch" in u]
        self.assertEqual(consultas, [{"virtualMatchString": ["cpe:2.3:a:graylog:graylog"],
                                "resultsPerPage": ["2000"], "startIndex": ["0"]}])

    def test_nvd_pagina(self):
        todas = ler("nvd_graylog.json")["vulnerabilities"]

        def pagina(url, corpo):
            i = int(parse_qs(urlsplit(url).query)["startIndex"][0])
            return {"totalResults": 2, "vulnerabilities": todas[i:i + 1]}
        s = self.graylog("6.0.5", virtualMatch=pagina, **{"api.github.com": [aviso_ghsa("< 0.1")]})
        self.assertEqual(por_id(s)["CVE-2025-46827"]["situacao"], "afeta")   # está na 2ª página

    def test_nvd_sem_limite_ou_com_update_e_conferir(self):
        for criterio, esperado in (("graylog:*:*", "conferir"), ("graylog:-:*", "conferir"),
                                   ("graylog:7.3.0:rc1", "conferir"), ("graylog:7.3.0:-", "afeta"),
                                   ("graylog:7.3.1:*", None), ("Graylog:7.3.0:*", "afeta"),
                                   ("outro:7.3.0:*", "conferir")):
            resposta = nvd(cve_nvd(f"cpe:2.3:a:graylog:{criterio}"))
            a = por_id(self.graylog("7.3.0", virtualMatch=resposta)).get("CVE-2026-0001")
            self.assertEqual(a and a["situacao"], esperado, criterio)

    def test_ghsa_sem_cve_entra(self):
        a = por_id(self.graylog("7.2.0"))["GHSA-rr36-2rmw-f3hf"]
        self.assertIsNone(a["cve"])
        self.assertIsNone(a["kev"])
        self.assertEqual((a["situacao"], a["corrigido_em"]), ("afeta", "7.1.12, 7.2.2"))
        self.assertEqual(a["url"], f"https://github.com/{GRAYLOG}/security/advisories/GHSA-rr36-2rmw-f3hf")

    def test_ghsa_pagina(self):
        proxima = "https://api.github.com/repositories/1/security-advisories?per_page=100&after=x"

        def pagina(url, corpo):
            if url == proxima:
                return [aviso_ghsa("< 7.3.1")]
            return [aviso_ghsa("< 0.1", id_="GHSA-1")], {"Link": f'<https://api.github.com/a>; rel="prev", <{proxima}>; rel={rel}'}
        for rel in ('"next"', "next"):
            s = self.graylog("7.3.0", **{"api.github.com": pagina})
            self.assertIn("GHSA-aaaa-bbbb-cccc", por_id(s))
            self.assertEqual(s["veredito"], "VULNERÁVEL")

    def test_ghsa_pagina_cheia_sem_link_falha(self):
        cheia = [aviso_ghsa("< 0.1", id_=f"GHSA-{i}") for i in range(100)]
        s = self.graylog("7.3.0", **{"api.github.com": cheia})
        self.assertEqual(s["veredito"], "INCONCLUSIVO")
        ultima = (cheia, {"Link": '<https://api.github.com/a>; rel="prev"'})
        s = self.graylog("7.3.0", **{"api.github.com": lambda u, c: ultima})
        self.assertEqual(s["veredito"], "NENHUM AVISO ENCONTRADO")

    def test_resposta_vazia_do_produto_inteiro_falha(self):
        for trecho, resposta in (("virtualMatch", nvd()), ("keywordSearch", nvd()), ("api.github.com", [])):
            s = self.graylog("7.3.0", **{trecho: resposta})
            self.assertIn("falhou", estados(s).values(), trecho)
            self.assertEqual(s["veredito"], "INCONCLUSIVO", trecho)

    def test_cve_sem_cpe_e_conferir(self):
        # caso real: "Graylog through 7.2.3", à espera de análise na NVD
        s = self.graylog("7.3.0", keywordSearch=ler("nvd_nome_graylog.json"))
        a = por_id(s)
        self.assertEqual(a["CVE-2026-142307"]["situacao"], "conferir")
        self.assertIn("Graylog through 7.2.3", a["CVE-2026-142307"]["faixa"])
        self.assertNotIn("CVE-2026-0001", a)                  # tem CPE, de outro produto
        self.assertEqual([x for x in a if x.startswith("CVE")], ["CVE-2026-142307", "CVE-2026-55425"])
        self.assertEqual(s["veredito"], "INCONCLUSIVO")

    def test_cve_sem_cpe_que_o_fabricante_avaliou(self):
        gh = [aviso_ghsa("7.1.0 - 7.1.3", "7.1.4", cve="CVE-2026-55425")]
        s = self.graylog("7.3.0", keywordSearch=ler("nvd_nome_graylog.json"), **{"api.github.com": gh})
        self.assertEqual(por_id(s)["GHSA-aaaa-bbbb-cccc"]["situacao"], "nao_afeta")

    def test_r2_5_configuracao_sem_cpe_conta_como_sem_cpe(self):
        for conf in ([], [{"nodes": []}], [{}], [{"nodes": [{"cpeMatch": []}]}], [{"nodes": [{"children": []}]}]):
            r = ler("nvd_nome_graylog.json")
            r["vulnerabilities"][0]["cve"]["configurations"] = conf
            a = por_id(self.graylog("7.3.0", keywordSearch=r))
            self.assertEqual(a.get("CVE-2026-142307", {}).get("situacao"), "conferir", conf)

    def test_cve_rejeitado_nao_entra(self):
        r = ler("nvd_nome_graylog.json")
        for v in r["vulnerabilities"]:
            v["cve"]["vulnStatus"] = "Rejected"
        self.assertEqual(self.graylog("7.3.0", keywordSearch=r)["veredito"], "NENHUM AVISO ENCONTRADO")

    def test_busca_por_nome_fora_do_ar(self):
        s = self.graylog("7.3.0", keywordSearch=OSError("fora"))
        self.assertEqual((estados(s)["NVD, busca por nome"], s["veredito"]), ("falhou", "INCONCLUSIVO"))

    def test_nvd_children(self):
        c = cve_nvd("cpe:2.3:a:graylog:graylog:7.3.0:*")
        c["configurations"] = [{"nodes": [{"children": c["configurations"][0]["nodes"]}]}]
        self.assertEqual(self.graylog("7.3.0", virtualMatch=nvd(c))["veredito"], "VULNERÁVEL")

    def test_ghsa_nome_combinado_conta(self):
        for nome in ("Graylog Server and Graylog Forwarder", "Graylog Forwarder, Graylog Server"):
            s = self.graylog("7.3.0", **{"api.github.com": [aviso_ghsa("< 7.3.1", pacote=nome)]})
            self.assertEqual(s["veredito"], "VULNERÁVEL", nome)
        for nome, veredito in (("OpenSearch and OpenSearch-Dashboards", "VULNERÁVEL"), ("OpenSearch Dashboards", "NENHUM AVISO ENCONTRADO"),
                               (" OpenSearch-Dashboards ", "NENHUM AVISO ENCONTRADO")):
            f = Fontes(**{"api.github.com": [aviso_ghsa("< 9.9.9", pacote=nome)]})
            self.assertEqual(consultar_produto("opensearch", "3.10.1", f)["veredito"], veredito, nome)

    def test_versao_incompleta_e_observada(self):
        for chave, versao, lida in (("graylog", "7.3", "7.3.0"), ("fortios", "9", "9.0.0"), ("opensearch", "9.9", "9.9.0")):
            s = consultar_produto(chave, versao, Fontes())
            self.assertEqual((s["versao"], s["veredito"]), (versao, "INCONCLUSIVO"))
            self.assertIn(lida, " ".join(s["observacoes"]))
        self.assertEqual(self.graylog("7.3.0")["observacoes"], [])
        self.assertEqual(consultar_produto("postgresql", "17.1", Fontes())["observacoes"], [])

    def test_versao_incompleta_em_mongodb_e_postgresql(self):
        for chave, versao, lida in (("mongodb", "7.0", "7.0.0"), ("postgresql", "16", "16.0")):
            s = consultar_produto(chave, versao, Fontes())
            self.assertEqual(s["veredito"], "INCONCLUSIVO")
            self.assertIn(f"versão incompleta: {versao} foi lida como {lida}", " ".join(s["observacoes"]))
        self.assertEqual(consultar_produto("mongodb", "7.0.5", Fontes())["observacoes"], [])

    def test_postgresql_antes_da_10(self):
        cpe = "cpe:2.3:a:postgresql:postgresql:*:*"
        for limites, esperado in ((dict(versionStartIncluding="9.6.0", versionEndExcluding="9.6.25"), "afeta"),
                                  (dict(versionEndIncluding="9.6.23"), "conferir")):
            s = consultar_produto("postgresql", "9.6.24", Fontes(virtualMatch=nvd(cve_nvd(cpe, **limites))))
            self.assertEqual((s["observacoes"], [a["situacao"] for a in s["avisos"]]), ([], [esperado]))
            self.assertNotEqual(s["veredito"], "NENHUM AVISO ENCONTRADO")

    def test_nvd_fim_inclusivo(self):
        real = nvd(cve_nvd("cpe:2.3:a:graylog:graylog:*:*", versionEndIncluding="7.2.2"))
        s = self.graylog("7.2.3", virtualMatch=real, **{"api.github.com": [aviso_ghsa("< 0.1")]})
        self.assertEqual((por_id(s)["CVE-2026-0001"]["situacao"], s["veredito"]), ("conferir", "INCONCLUSIVO"))
        s = self.graylog("7.3.0", virtualMatch=real, **{"api.github.com": [aviso_ghsa("< 0.1")]})
        self.assertEqual(s["veredito"], "NENHUM AVISO ENCONTRADO")

    def test_nvd_versao_exata_conta_como_fim(self):
        # forma real: CVE-2026-1435 a 1441 têm só a CPE 2.2.3 e não estão no GitHub do Graylog
        def com(chave, versao, *exatas):
            cpe = consultar.PRODUTOS[chave]["cpe"]
            c = cve_nvd(f"{cpe}:{exatas[0]}")
            for e in exatas[1:]:
                c["configurations"] += cve_nvd(f"{cpe}:{e}")["configurations"]
            s = consultar_produto(chave, versao, Fontes(virtualMatch=nvd(c)))
            return por_id(s).get("CVE-2026-0001", {}).get("situacao"), s["veredito"]
        limpo, duvida = (None, "NENHUM AVISO ENCONTRADO"), ("conferir", "INCONCLUSIVO")
        varias = ("7.2.1:*", "7.2.2:*", "7.2.3:*")
        for chave, versao, exatas, esperado in (
            ("graylog", "7.2.3", ("7.2.2:*",), duvida), ("opensearch", "3.10.1", ("3.10.0:*",), duvida),
            ("graylog", "7.3.0", ("7.2.2:*",), limpo), ("graylog", "7.2.2", ("7.2.3:*",), limpo),
            ("graylog", "7.2.3", varias, ("afeta", "VULNERÁVEL")), ("graylog", "7.2.4", varias, duvida),
            ("graylog", "7.2.3", ("7.2.2:rc1",), duvida), ("graylog", "7.2.2", ("7.2.2:rc1",), duvida),
            ("graylog", "7.3.0", ("7.2.2:rc1",), limpo),
            # com fonte `manual`, a página do fabricante cobre: nada muda
            ("mongodb", "8.0.5", ("8.0.4:*",), (None, "INCONCLUSIVO")),
            ("postgresql", "17.2", ("17.1:*",), (None, "INCONCLUSIVO")),
        ):
            self.assertEqual(com(chave, versao, *exatas), esperado, (chave, versao, exatas))
        self.assertIsNone(com("fortios", "7.4.13", "7.4.1:*")[0])

    def test_nvd_fim_inclusivo_perde_para_o_fabricante(self):
        cpe = "cpe:2.3:a:graylog:graylog"
        for real in (nvd(cve_nvd(f"{cpe}:*:*", versionEndIncluding="7.2.2")), nvd(cve_nvd(f"{cpe}:7.2.2:*"))):
            for faixa, corrigido, esperado, veredito in (
                ("<= 7.2.2", "7.2.3", "nao_afeta", "NENHUM AVISO ENCONTRADO"),
                ("<= 7.2.3", None, "afeta", "VULNERÁVEL"), ("<= 7.2.2", None, "conferir", "INCONCLUSIVO"),
            ):
                gh = [aviso_ghsa(faixa, corrigido, cve="CVE-2026-0001")]
                s = self.graylog("7.2.3", virtualMatch=real, **{"api.github.com": gh})
                self.assertEqual(([a["situacao"] for a in s["avisos"]], s["veredito"]), ([esperado], veredito), faixa)

    def test_csaf_fim_inclusivo(self):
        af = ["FortiOS >=7.4.0|<=7.4.9"]
        self.assertEqual(self.csaf("7.4.10", known_affected=af), "conferir")
        self.assertEqual(self.csaf("7.4.10", known_affected=af, known_not_affected=["FortiOS-7.4.10"]), "nao_afeta")

    def csaf(self, versao, **status):
        d = ler("csaf_fg-ir-26-291.json")
        d["vulnerabilities"][0]["product_status"] = status
        return por_id(consultar_produto("fortios", versao, Fontes(**{"26-291.json": d}))).get("FG-IR-26-291", {}).get("situacao")

    def test_csaf_em_investigacao(self):
        af = {"known_affected": ["FortiOS 8.0.0"], "known_not_affected": ["FortiOS/ 7.4 all versions"]}
        for texto, esperado in (("FortiOS 7.4 all versions", "conferir"), ("FortiOS", "conferir"),
                                ("FortiOS algumas", "conferir"), ("FortiOS 7.6 all versions", "nao_afeta"),
                                ("FortiProxy 7.4.3", "nao_afeta")):
            self.assertEqual(self.csaf("7.4.3", under_investigation=[texto], **af), esperado, texto)

    def test_r2_csaf_antes_da_corrigida_do_ramo(self):
        for versao, af, nao, esperado in (
            ("7.4.10", ["FortiOS >=7.4.0|<=7.4.9"], ["FortiOS-7.4.11"], "conferir"),
            ("7.4.11", ["FortiOS >=7.4.0|<=7.4.9"], ["FortiOS-7.4.11"], "nao_afeta"),
            ("7.4.10", ["FortiOS >=7.4.0|<=7.4.9"], ["FortiOS-upcoming  7.4.11"], "conferir"),
            ("7.4.10", ["FortiOS >=7.4.0|<=7.4.9"], ["FortiOS 7.4 build novo"], "conferir"),
            ("7.4.3", [], ["FortiOS-7.4.13"], "conferir"), ("7.4.3", [], ["FortiOS/ 7.4 all versions"], "nao_afeta"),
            ("7.2.3", ["FortiOS >=7.0.0|<=7.0.5", "FortiOS >=7.4.0|<=7.4.3"],
             ["FortiOS-7.0.6", "FortiOS-7.4.4", "FortiOS/ 7.2 all versions"], "nao_afeta"),
        ):
            self.assertEqual(self.csaf(versao, known_affected=af, known_not_affected=nao), esperado, (versao, af, nao))

    def test_r5_csaf_corrigida_so_em_outro_ramo(self):
        af = ["FortiOS >=7.4.0|<=7.4.9", "FortiOS >=7.6.0|<=7.6.3"]
        for versao, nao, esperado in (
            ("7.4.10", ["FortiOS-7.6.4"], "conferir"), ("7.6.4", ["FortiOS-7.6.4"], "nao_afeta"),
            ("7.4.10", ["FortiOS-7.4.10", "FortiOS-7.6.4"], "nao_afeta"),
            ("7.4.12", ["FortiOS-7.4.10", "FortiOS-7.6.4"], "nao_afeta"),
        ):
            self.assertEqual(self.csaf(versao, known_affected=af, known_not_affected=nao), esperado, (versao, nao))

    def test_csaf_nome_do_produto(self):
        for nome in ("Fortinet FortiOS 7.4.3", "fortios 7.4.3", "FORTIOS/7.4.3"):
            self.assertEqual(self.csaf("7.4.3", known_affected=[nome]), "afeta", nome)

    def test_ghsa_proxima_pagina_ruim_falha(self):
        for proxima in ("https://exemplo.test/x", f"https://api.github.com/repos/{GRAYLOG}/security-advisories?per_page=100"):
            s = self.graylog("7.3.0", **{"api.github.com": lambda u, c: ([aviso_ghsa("< 0.1")], {"link": f'<{proxima}>; rel="next"'})})
            self.assertEqual(s["veredito"], "INCONCLUSIVO", proxima)     # outro host, ou laço
            self.assertNotIn("exemplo.test", str(self.fontes.chamadas))

    def test_ghsa_outro_pacote_nao_conta(self):
        s = self.graylog("7.3.0", **{"api.github.com": [
            aviso_ghsa("<= 7.5", pacote="Graylog Forwarder")]})
        self.assertEqual((s["avisos"], s["veredito"]), ([], "NENHUM AVISO ENCONTRADO"))

    def test_ghsa_pacote_sem_nome_conta(self):
        for nome in ("", None):
            s = self.graylog("7.3.0", **{"api.github.com": [aviso_ghsa("< 7.3.1", pacote=nome)]})
            self.assertEqual(s["veredito"], "VULNERÁVEL", nome)
        sem_pacote = dict(aviso_ghsa(None), vulnerabilities=[])
        s = self.graylog("7.3.0", **{"api.github.com": [sem_pacote]})
        self.assertEqual(s["veredito"], "INCONCLUSIVO")

    def test_opensearch_nome_com_espaco_e_plugin_de_seguranca(self):
        a = por_id(consultar_produto("opensearch", "2.19.3", Fontes()))
        self.assertEqual(a["GHSA-x5hg-x4gv-j98m"]["situacao"], "afeta")
        self.assertEqual(a["GHSA-94rx-w76m-99pj"]["situacao"], "afeta")
        self.assertEqual(a["GHSA-68xw-fqpj-h922"]["situacao"], "nao_afeta")

    def test_csaf_afetado_e_nao_afetado(self):
        for versao, esperado in (("8.0.3", "afeta"), ("7.4.3", "nao_afeta"), ("8.0.4", "nao_afeta"),
                                 ("7.0.17", "conferir"), ("8.1.0", "nao_afeta")):   # 7.0: o aviso não cita
            s = consultar_produto("fortios", versao, Fontes())
            a = por_id(s)["FG-IR-26-291"]
            self.assertEqual((a["cve"], a["situacao"]), ("CVE-2026-149133", esperado), versao)
        self.assertEqual((a["cvss"], a["corrigido_em"]), (7.5, "upcoming 8.0.4"))
        self.assertIn("só os avisos do RSS (50 mais recentes na medição de 2026-12-29)",
                      [f["nota"] for f in s["fontes"]])

    def test_csaf_sem_lista_de_produtos_e_conferir(self):
        a = por_id(consultar_produto("fortios", "9.9.9", Fontes()))["FG-IR-26-188"]
        self.assertEqual((a["cve"], a["situacao"]), (None, "conferir"))
        self.assertEqual(a["url"], "https://fortiguard.fortinet.com/psirt/FG-IR-26-188")

    def test_csaf_fora_do_ar_mantem_os_outros(self):
        s = consultar_produto("fortios", "8.0.3", Fontes(**{"26-188.json": OSError("fora")}))
        self.assertEqual(estados(s)["Fortinet PSIRT"], "falhou")
        self.assertEqual(por_id(s)["FG-IR-26-291"]["situacao"], "afeta")

    def test_fortios_nunca_da_nenhum_aviso(self):
        # o RSS é uma janela, e a NVD está parcial: aviso entre as duas não aparece em nenhuma
        rss = re.sub(rb"<item>.*26-188.*</item>", b"", (DADOS / "fortinet_rss.xml").read_bytes())
        s = consultar_produto("fortios", "9.9.9", Fontes(**{"rss/ir.xml": rss}))
        self.assertEqual({a["situacao"] for a in s["avisos"]}, {"nao_afeta"})
        self.assertEqual(s["veredito"], "INCONCLUSIVO")

    def test_sistema_so_suporte(self):
        s = consultar_produto("ubuntu", "24.04", Fontes())
        self.assertEqual(s["suporte"], {"ultima": "24.04.5", "fim_de_suporte": "2029-05-31"})
        self.assertEqual((s["avisos"], s["veredito"]), ([], "INCONCLUSIVO"))
        self.assertIn("manual", estados(s).values())

    def test_suporte_pelo_ramo(self):
        s = self.graylog("7.1.0")["suporte"]
        self.assertEqual(s, {"ultima": "7.1.13", "fim_de_suporte": "2027-05-04"})
        s = consultar_produto("fortios", "7.4.3", Fontes())["suporte"]
        self.assertEqual(s, {"ultima": None, "fim_de_suporte": "2028-11-11"})
        self.assertEqual(self.graylog("70.1.0")["suporte"], {"ultima": None, "fim_de_suporte": None})

    def test_mesmo_cve_em_duas_fontes(self):
        s = self.graylog("6.0.5")
        linhas = [a for a in s["avisos"] if a["cve"] == "CVE-2025-46827"]
        self.assertEqual(len(linhas), 1)
        self.assertEqual(linhas[0]["fontes"], [f"GitHub {GRAYLOG}", "NVD"])
        self.assertEqual((linhas[0]["id"], linhas[0]["situacao"]), ("GHSA-76vf-mpmx-777j", "afeta"))

    def test_divergencia_vira_conferir(self):
        # caso real: a NVD diz 5.1.0 a 5.1.2, o GitHub diz <= 5.1.0
        gh = [aviso_ghsa("<= 5.1.0", "5.1.1", id_="GHSA-g96c-x7rh-99r3", cve="CVE-2023-41045")]
        real = [v["cve"] for v in ler("nvd_graylog.json")["vulnerabilities"] if v["cve"]["id"] == "CVE-2023-41045"]
        s = self.graylog("5.1.2", virtualMatch=nvd(*real), **{"api.github.com": gh})
        a = por_id(s)["GHSA-g96c-x7rh-99r3"]
        self.assertEqual((a["situacao"], s["veredito"]), ("conferir", "INCONCLUSIVO"))
        self.assertIn("<= 5.1.0", a["faixa"])
        self.assertIn(">= 5.1.0, < 5.1.3", a["faixa"])

    def test_kev_epss_preenchidos(self):
        a = por_id(consultar_produto("fortios", "7.4.3", Fontes()))
        self.assertEqual((a["CVE-2025-68686"]["kev"], a["CVE-2025-68686"]["epss"]), (True, 0.29499))
        self.assertEqual((a["CVE-2024-46665"]["kev"], a["CVE-2024-46665"]["epss"]), (False, 0.00531))
        self.assertIsNone(a["FG-IR-26-291"]["epss"])          # a FIRST não devolveu

    def test_kev_vazio_falha(self):
        s = consultar_produto("fortios", "7.4.3", Fontes(**{"cisa.gov": {"vulnerabilities": []}}))
        self.assertEqual(estados(s)["CISA KEV"], "falhou")
        self.assertEqual({a["kev"] for a in s["avisos"]}, {None})

    def test_enriquecimento_fora_nao_muda_veredito(self):
        fora = {h: OSError("fora") for h in ("cisa.gov", "first.org", "endoflife.date")}
        s = self.graylog("6.0.5", **fora)
        a = por_id(s)["GHSA-76vf-mpmx-777j"]
        self.assertEqual((s["veredito"], a["kev"], a["epss"]), ("VULNERÁVEL", None, None))
        self.assertEqual(s["suporte"], {"ultima": None, "fim_de_suporte": None})
        e = estados(s)
        self.assertEqual([e["CISA KEV"], e["FIRST EPSS"], e["endoflife.date"]], ["falhou"] * 3)
        s = self.graylog("7.3.0", **fora)
        self.assertEqual(s["veredito"], "NENHUM AVISO ENCONTRADO")

    def test_manual_nunca_da_nenhum_aviso(self):
        s = consultar_produto("postgresql", "17.1", Fontes())
        self.assertEqual((s["avisos"], s["veredito"]), ([], "INCONCLUSIVO"))
        manual = [f for f in s["fontes"] if f["estado"] == "manual"]
        self.assertEqual([f["url"] for f in manual], ["https://www.postgresql.org/support/security/"])

    def test_nenhum_aviso(self):
        s = self.graylog("7.3.0")
        self.assertEqual({a["situacao"] for a in s["avisos"]}, {"nao_afeta"})
        self.assertEqual(set(estados(s).values()), {"ok"})
        self.assertEqual(s["veredito"], "NENHUM AVISO ENCONTRADO")
        self.assertEqual(set(s), {"produto", "versao", "consultado_em", "observacoes", "suporte", "fontes", "avisos", "veredito"})
        self.assertEqual(set(s["avisos"][0]), {"id", "cve", "faixa", "situacao", "corrigido_em", "cvss", "kev",
                                               "epss", "url", "fontes"})

    def test_versao_nao_numerica_nunca_da_nenhum_aviso(self):
        for versao in ("7.3.0-rc1", "latest", "*"):
            s = self.graylog(versao, **{"api.github.com": [aviso_ghsa("< 0.1", pacote="Graylog Forwarder")]})
            self.assertEqual(s["veredito"], "INCONCLUSIVO", versao)

    def test_afeta_vem_primeiro(self):
        ordem = [a["situacao"] for a in consultar_produto("fortios", "7.4.3", Fontes())["avisos"]]
        self.assertEqual(ordem, sorted(ordem, key=("afeta", "conferir", "nao_afeta").index))


class TestPacote(SemRede):
    ALVO = ("Ubuntu:24.04:LTS", "openssl", "3.0.13-0ubuntu3")

    def test_osv_afeta(self):
        s = consultar_pacote(*self.ALVO, Fontes())
        a = por_id(s)["UBUNTU-CVE-2024-6119"]
        self.assertEqual((a["cve"], a["situacao"], a["corrigido_em"]), ("CVE-2024-6119", "afeta", "3.0.13-0ubuntu3.4"))
        self.assertEqual(s["veredito"], "VULNERÁVEL")

    def test_osv_aviso_com_varios_cves(self):
        vulns = [{"id": "USN-1-1", "upstream": ["CVE-2026-0001", "CVE-2026-0002"]},
                 {"id": "GHSA-x", "aliases": ["PYSEC-1", "CVE-2026-0003"]}, {"id": "MAL-1"}]
        s = consultar_pacote(*self.ALVO, Fontes(osv={"vulns": vulns}))
        self.assertEqual({(a["id"], a["cve"]) for a in s["avisos"]},
                         {("USN-1-1", "CVE-2026-0001"), ("USN-1-1", "CVE-2026-0002"),
                          ("GHSA-x", "CVE-2026-0003"), ("MAL-1", None)})

    def test_osv_pagina(self):
        def pagina(url, corpo):
            if corpo.get("page_token") == "t2":
                return {"vulns": [{"id": "CVE-2026-0009"}]}
            return {"next_page_token": "t2"}
        s = consultar_pacote(*self.ALVO, Fontes(osv=pagina))
        self.assertEqual(s["avisos"][0]["cve"], "CVE-2026-0009")
        self.assertEqual(s["veredito"], "VULNERÁVEL")

    def test_osv_token_repetido_falha(self):
        s = consultar_pacote(*self.ALVO, Fontes(osv={"next_page_token": "t"}))
        self.assertEqual((estados(s)["OSV"], s["veredito"]), ("falhou", "INCONCLUSIVO"))

    def test_osv_fora_do_ar(self):
        s = consultar_pacote(*self.ALVO, Fontes(osv=OSError("fora")))
        self.assertEqual((estados(s)["OSV"], s["veredito"]), ("falhou", "INCONCLUSIVO"))

    def test_osv_pacote_desconhecido_nao_e_nenhum_aviso(self):
        # caso real: libssl3 (binário) devolve {} e openssl (fonte) devolve 63 avisos
        s = consultar_pacote("Ubuntu:24.04:LTS", "libssl3", "3.0.13-0ubuntu3", Fontes(osv={}))
        self.assertEqual((estados(s)["OSV"], s["veredito"]), ("falhou", "INCONCLUSIVO"))

    def test_versao_que_nao_comeca_por_numero(self):
        for versao in ("latest", "*", "vazio"):
            f = Fontes(osv=lambda u, c: {} if "version" in c else ler("osv_openssl.json"))
            s = consultar_pacote("npm", "openssl", versao, f)
            self.assertEqual((estados(s)["OSV"], s["veredito"]), ("falhou", "INCONCLUSIVO"), versao)
            self.assertIn("versão", s["fontes"][0]["nota"])

    def test_v_na_frente_sai_antes_da_osv(self):
        # caso real: Debian:12 xz-utils v5.2.0 devolvia vazio, e 5.2.0 devolve 4 avisos
        for ecossistema in ("Debian:12", "npm", "Go"):
            f = Fontes(osv=lambda u, c: {} if c.get("version", "").startswith("v") else ler("osv_openssl.json"))
            s = consultar_pacote(ecossistema, "openssl", "v5.2.0", f)
            self.assertEqual({c["version"] for _, c in f.chamadas if c and "version" in c}, {"5.2.0"})
            self.assertEqual((s["versao"], s["veredito"]), ("v5.2.0", "VULNERÁVEL"))
            self.assertIn("5.2.0", " ".join(s["observacoes"]))
        self.assertEqual(consultar_pacote("npm", "openssl", "5.2.0", Fontes())["observacoes"], [])

    def test_r2_4_curinga_nao_e_versao(self):
        for versao in ("4.17.x", "4.X", "4.17.*", "4.17-latest", "4.17-LATEST", "4.17.20 || 5", "4.17.20, 5", "1.0 - 2.0"):
            f = Fontes(osv=lambda u, c: {} if "version" in c else ler("osv_openssl.json"))
            s = consultar_pacote("npm", "openssl", versao, f)
            self.assertEqual((estados(s)["OSV"], s["veredito"]), ("falhou", "INCONCLUSIVO"), versao)
        for versao in ("3.0.13-0ubuntu3", "1:9.6p1-3ubuntu13~x86.1", "3.3.0-r1", "v0.17.0", "2.0.0+incompatible"):
            self.assertEqual(consultar_pacote("npm", "openssl", versao, Fontes())["veredito"], "VULNERÁVEL", versao)

    def test_osv_pacote_conhecido_sem_aviso(self):
        f = Fontes(osv=lambda u, c: {} if "version" in c else ler("osv_openssl.json"))
        s = consultar_pacote(*self.ALVO, f)
        self.assertEqual((s["avisos"], s["veredito"]), ([], "NENHUM AVISO ENCONTRADO"))


class TestSaida(SemRede):
    HOSTS = {"services.nvd.nist.gov", "api.github.com", "filestore.fortinet.com", "endoflife.date",
             "www.cisa.gov", "api.first.org", "api.osv.dev"}
    PARAMETROS = {"services.nvd.nist.gov": {"virtualMatchString", "keywordSearch", "resultsPerPage", "startIndex"},
                  "api.github.com": {"per_page"}, "api.first.org": {"cve"}}

    def test_so_produto_e_versao_saem(self):
        f = Fontes()
        for chave in consultar.PRODUTOS:
            consultar_produto(chave, "7.4.3", f)
        consultar_pacote("Ubuntu:24.04:LTS", "openssl", "3.0.13-0ubuntu3", f)
        self.assertEqual({urlsplit(u).netloc for u, _ in f.chamadas}, self.HOSTS)
        for url, corpo in f.chamadas:
            p = urlsplit(url)
            self.assertEqual(p.scheme, "https")
            self.assertLessEqual(set(parse_qs(p.query)), self.PARAMETROS.get(p.netloc, set()), url)
            if corpo is not None:
                self.assertEqual((p.netloc, corpo), ("api.osv.dev", {
                    "package": {"ecosystem": "Ubuntu:24.04:LTS", "name": "openssl"}, "version": "3.0.13-0ubuntu3"}))

    def test_link_do_rss_para_outro_host_falha(self):
        rss = (DADOS / "fortinet_rss.xml").read_bytes().replace(b"filestore.fortinet.com", b"exemplo.test")
        f = Fontes(**{"rss/ir.xml": rss})
        s = consultar_produto("fortios", "9.9.9", f)
        self.assertEqual(estados(s)["Fortinet PSIRT"], "falhou")
        self.assertNotIn("exemplo.test", str(f.chamadas))

    def test_cve_de_fonte_externa_so_sai_no_formato(self):
        f = Fontes(**{"api.github.com": [aviso_ghsa("< 9", cve="CVE-2026-1&x=segredo")]})
        a = por_id(consultar_produto("graylog", "7.3.0", f))["GHSA-aaaa-bbbb-cccc"]
        self.assertIsNone(a["cve"])
        self.assertNotIn("segredo", str(f.chamadas))


class TestCli(SemRede):
    def rodar(self, *args):
        fora, erro = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(fora), contextlib.redirect_stderr(erro):
            try:
                codigo = consultar.main(list(args), Fontes())
            except SystemExit as e:
                codigo = e.code
        return codigo, fora.getvalue(), erro.getvalue()

    def test_produto_desconhecido(self):
        codigo, fora, erro = self.rodar("produto", "produto-x", "1.0")
        self.assertEqual((codigo, fora), (2, ""))
        for chave in ("fortios", "mongodb", "opensearch", "graylog", "postgresql",
                      "ubuntu", "debian", "alpine", "amazon-linux"):
            self.assertIn(chave, erro)

    def test_uso_errado(self):
        for args in ((), ("produto", "fortios"), ("pacote", "npm", "x"), ("outro", "a", "b"), ("produto", "fortios", " ")):
            codigo, fora, _ = self.rodar(*args)
            self.assertEqual((codigo, fora), (2, ""), args)

    def test_veredito_sai_com_zero(self):
        for args, veredito in ((("produto", "graylog", "7.2.0"), "VULNERÁVEL"),
                               (("produto", "graylog", "7.3.0"), "NENHUM AVISO ENCONTRADO"),
                               (("pacote", "npm", "openssl", "1"), "VULNERÁVEL")):
            codigo, fora, erro = self.rodar(*args)
            self.assertEqual((codigo, erro, json.loads(fora)["veredito"]), (0, "", veredito))


class TestBaixar(SemRede):
    """O ponto de rede: `_abrir` é trocado; nada sai."""

    def erro(self, codigo):
        return urllib.error.HTTPError("https://api.osv.dev/", codigo, "x", email.message.Message(), io.BytesIO())

    def baixar(self, *respostas):
        self.abrir = mock.Mock(side_effect=respostas)
        with mock.patch.object(consultar, "_abrir", self.abrir), mock.patch.object(consultar.time, "sleep"):
            return consultar.baixar("https://api.osv.dev/v1/query")

    def test_uma_nova_tentativa_em_429_e_5xx(self):
        for codigo in (429, 503):
            self.assertEqual(self.baixar(self.erro(codigo), (b"ok", {})), (b"ok", {}))
            with self.assertRaises(OSError):
                self.baixar(self.erro(codigo), self.erro(codigo), (b"ok", {}))
            self.assertEqual(self.abrir.call_count, 2)

    def test_outros_erros_nao_repetem(self):
        for e in (self.erro(403), self.erro(404), TimeoutError("tempo")):
            with self.assertRaises(OSError):
                self.baixar(e, (b"ok", {}))
            self.assertEqual(self.abrir.call_count, 1)

    def test_corpo_cortado_vira_oserror(self):
        with self.assertRaises(OSError):
            self.baixar(consultar.http.client.IncompleteRead(b"x"))

    def test_redirecionamento_para_outro_host_e_recusado(self):
        r = consultar._MesmosHosts()
        pedido = consultar.urllib.request.Request("https://api.osv.dev/v1/query")
        with self.assertRaises(OSError):
            r.redirect_request(pedido, None, 302, "x", {}, "https://exemplo.test/")


if __name__ == "__main__":
    unittest.main()
