import ast
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "skills" / "hardening-infra" / "scripts"))
import limpar_export  # noqa: E402
from limpar_export import FormatoInvalido, limpar, main  # noqa: E402

MARCA = "# stanlee: export limpo v1"
R = "<REMOVIDO>"


# Segredo ficticio, montado em tempo de execucao para o gitleaks nao acusar o repo.
def seg(nome, n=12):
    return ("Zq7" + nome.swapcase() + "xK9" * n)[:n]


def longo(n=44):
    return ("aB3dE5" * n)[:n]


def pem(tipo="PRIVATE KEY"):
    corpo = [longo(64), longo(64)[::-1], "Qz9" + "k="]
    tracos = "-" * 5
    return [f"{tracos}BEGIN {tipo}{tracos}", *corpo, f"{tracos}END {tipo}{tracos}"]


def forti(*linhas, config="system global"):
    return "\n".join(["#config-version=FGT60F-7.4.3-FW-build2573-240201:opmode=0:vdom=0:user=admin",
                      f"config {config}", *linhas, "end", ""])


class Base(unittest.TestCase):
    def limpo(self, texto, formato, *segredos):
        saida, n = limpar(texto, formato)
        for s in segredos:
            self.assertNotIn(s, saida)
        if segredos:
            self.assertGreater(n, 0)
        return saida

    def falha(self, texto, formato, linha=None):
        with self.assertRaises(FormatoInvalido) as c:
            limpar(texto, formato)
        if linha is not None:
            self.assertEqual(c.exception.linha, linha)
        return c.exception

    def igual(self, texto, formato):
        self.assertEqual(limpar(texto, formato), (f"{MARCA}\n{texto}", 0))


class TestFortigate(Base):
    def test_fortigate_enc_e_psk(self):
        a, b, c = seg("enc", 24), seg("psk"), seg("outra", 20)
        s = self.limpo(forti(f"    set password ENC {a}", f"    set psksecret {b}",
                             f"    set campo-novo ENC {c}"), "fortigate", a, b, c)
        self.assertIn(f"    set password {R}\n    set psksecret {R}\n    set campo-novo {R}\n", s)

    def test_fortigate_chave_multilinha(self):
        for chave in ("private-key", "certificate"):
            bloco = pem()
            t = forti('    edit "vpn"', f'        set {chave} "' + "\n".join(bloco) + '"',
                      "        set port 443", "    next", config="vpn certificate local")
            s = self.limpo(t, "fortigate", *bloco)
            self.assertIn(f'set {chave} "{R}"\n        set port 443\n', s)

    def test_fortigate_snmp_community(self):
        nome = seg("snmp", 9)
        t = forti("    edit 1", "        config hosts", "            edit 1", "            next",
                  "        end", f'        set name "{nome}"', "    next", config="system snmp community")
        t += forti('    edit "regra-a"', '        set name "regra-a"', "    next", config="firewall policy")
        s = self.limpo(t, "fortigate", nome)
        self.assertIn('set name "regra-a"', s)

    def test_snmp_public_nao_trava_a_conferencia(self):
        t = forti("    edit 1", '        set name "public"', "    next", config="system snmp community")
        s = self.limpo(t + forti("    set public-ip 192.0.2.1"), "fortigate")
        self.assertIn(f"set name {R}", s)
        self.assertIn("set public-ip 192.0.2.1", s)

    def test_chaves_do_fabricante(self):
        for chave in ("passwd", "auth-pwd", "priv-pwd", "fixedkey", "server-key", "ppk-secret",
                      "passphrase", "sae-password", "key", "secondary-key", "key-string", "authkey",
                      "enckey", "md5-key", "access-key", "seed", "activation-code", "sim1-pin",
                      "ddns-key", "keytab", "eab-key-hmac", "key-outbound", "login-passwd"):
            with self.subTest(chave):
                v = seg(chave, 8)
                self.limpo(forti(f"    set {chave} {v}"), "fortigate", v)

    def test_aspas_escapadas_e_multilinha(self):
        a, b = seg("aa", 8), seg("bb", 8)
        t = forti(f'    set passwd "{a}\\" {b}"', f'    set passphrase "{a}', f'{b}\\\\"', "    set port 1")
        self.assertIn("set port 1", self.limpo(t, "fortigate", a, b))

    def test_texto_livre(self):
        v = seg("livre", 9)
        for linha in (f'set comments "senha do tunel {v}"', f'set comment "token={v}"',
                      f'set script "config user local\nedit a\nset passwd {v}\nend"',
                      f'set http-body "{{\\"token\\": \\"{v}\\"}}"', f'set headers "Authorization: Bearer {v}"',
                      f'set uri "https://ana:{v}@exemplo.test/x"', f'set script "set passwd {v}"'):
            with self.subTest(linha.partition(" ")[0] + linha[:14]):
                self.limpo(forti("    " + linha), "fortigate", v)

    def test_cabecalho_http(self):
        v = seg("hd", 8)
        t = forti("    edit 1", '        set key "X-Exemplo"', f'        set value "{v}"', "    next",
                  config="http-headers")
        self.limpo(t, "fortigate", v)

    def test_url_de_webhook_sai(self):
        v = longo(24)
        for url in (f"https://hooks.exemplo.test/services/T01/B02/{v}", f"hooks.exemplo.test/x/{v[:10]}",
                    f"http://chat:8065/hooks/{v[:12]}", f"https://api.exemplo.test/v1/{v[:18]}/enviar",
                    f"https://api.exemplo.test/enviar?sig={v[:9]}&api-version=1"):
            with self.subTest(url[:22]):
                self.limpo(forti(f'    set uri "{url}"'), "fortigate", url.rpartition("/")[2]
                           if "enviar" not in url else v[:9])

    def test_webhook_curto_em_automacao(self):
        t = forti('    set uri "chat.exemplo.test/api/abc12"', config="system automation-action")
        self.assertIn(f'"chat.exemplo.test/{R}"', self.limpo(t, "fortigate", "abc12"))

    def test_senha_curta_numerica_sai(self):
        self.assertIn(f"set password {R}\n", self.limpo(forti("    set password 12345"), "fortigate", "12345"))

    def test_nome_de_objeto_nao_trava(self):
        serie = "FTKMOB" + "1A2B3C4D"
        t = forti(f'    edit "{serie}"', "    next", config="user fortitoken")
        t += forti(f'    set fortitoken "{serie}"', config="user local")
        self.assertIn(f"set fortitoken {R}", self.limpo(t, "fortigate"))

    def test_linha_ou_aspas_fora_do_formato(self):
        self.falha(forti("    FGT # show"), "fortigate", 3)
        self.falha(forti('    set alias "sem fim'), "fortigate", 3)
        self.falha(forti('    set alias "a"b" c'), "fortigate", 3)


class TestYaml(Base):
    def test_yaml_bloco(self):
        a, b = seg("um", 9), seg("dois", 9)
        for ind in ("|", ">-", "|2", "!!binary |", "&x |"):
            with self.subTest(ind):
                t = f"tls:\n  keyPassword: {ind}\n    {a}\n\n    {b}\n  porta: 9200\n"
                self.assertIn(f"  keyPassword: {R}\n  porta: 9200\n", self.limpo(t, "yaml", a, b))

    def test_yaml_aninhado_e_lista(self):
        a, b, c, d = (seg(x, 9) for x in ("a1", "b2", "c3", "d4"))
        t = (f"security:\n  ldap:\n    bind:\n      queryPassword: '{a}'\n      method: simple\n"
             f"tokens:\n- {b}\n-   {c}\ncredentials:\n  - user: ana\n    valor: {d}\nnet:\n  port: 27017\n")
        s = self.limpo(t, "yaml", a, b, c, d)
        self.assertIn("      method: simple\n", s)
        self.assertIn("net:\n  port: 27017\n", s)

    def test_yaml_escalar_em_varias_linhas(self):
        a, b = seg("a1", 9), seg("b2", 9)
        for v in (f"{a}\n    {b}", f'"{a}\n    {b}"', f"'{a}''\n\n    {b}'", f"\n    {a} {b}",
                  f'\n    # nota\n    "{a} {b}"', f"\n    |\n    {a}\n    {b}"):
            with self.subTest(v[:3]):
                s = self.limpo(f"x:\n  password: {v}\n  porta: 1\n", "yaml", a, b)
                self.assertIn("  porta: 1\n", s)

    def test_yaml_chave_com_aspas_e_nome_ao_lado(self):
        v = seg("q", 9)
        self.limpo(f'"password" : {v}\n', "yaml", v)
        self.limpo(f"- name: DB_PASSWORD\n  value: {v}\n", "yaml", v)
        self.limpo(f"headers:\n  Authorization: ApiKey {v}\n", "yaml", v)
        self.limpo(f"env:\n  - DB_PASSWORD={v}\n", "yaml", v)

    def test_yaml_em_linha_falha(self):
        v = seg("fl", 9)
        for t in (f"a: 1\nb: {{password: {v}}}\n", f"a: 1\nb: [{{'api-key': {v}}}]\n",
                  f"a: 1\npasswords: [{v}, b]\n", f"a: 1\nb: {{x: 1,\n  \"token\": {v}}}\n"):
            with self.subTest(t[5:12]):
                self.assertNotIn(v, str(self.falha(t, "yaml", 2)))

    def test_yaml_ambiguo_falha(self):
        v = seg("amb", 9)
        self.falha(f"x: &s {v}\npassword: *s\n", "yaml", 2)
        self.falha(f"? password\n: {v}\n", "yaml", 1)
        self.falha(f"a:\n\tpassword: {v}\n", "yaml", 2)
        self.falha(f'"pass\\x77ord": {v}\n', "yaml", 1)
        self.falha(f"a: b\n  {v}: c\n", "yaml", 1)


class TestConf(Base):
    def test_conf_graylog(self):
        a, b, c = seg("pepper", 20), longo(64).lower(), seg("mongo", 10)
        t = (f"is_leader = true\npassword_secret = {a}\nroot_password_sha2 = {b}\n"
             f"mongodb_uri = mongodb://grayuser:{c}@db1:27017,db2:27017/graylog?replicaSet=rs01&tls=true\n")
        s = self.limpo(t, "conf", a, b, c, "grayuser")
        self.assertIn(f"mongodb_uri = mongodb://{R}@db1:27017,db2:27017/graylog?replicaSet=rs01&tls=true\n", s)

    def test_uri_com_usuario_igual_ao_banco(self):
        v = seg("uri", 9)
        self.assertIn("@db1/graylog\n", self.limpo(f"mongodb_uri = mongodb://graylog:{v}@db1/graylog\n", "conf", v))

    def test_uri_com_senha_estranha(self):
        a, b = seg("p1", 8), seg("p2", 8)
        for meio in ("@", "/", '"', "#", ":", " "):
            with self.subTest(meio):
                self.limpo(f"u = http://n1:9200,http://ana:{a}{meio}{b}@n2:9200\n", "conf", a, b)

    def test_conf_postgres_conninfo(self):
        a, b = seg("pg", 9), seg("resto", 9)
        for v in (a, f"''{a} {b}''", f"\\'{a} {b}\\'", f"{a}\\ {b}", f"''{a}\\'' x={b}''"):
            with self.subTest(v[:2]):
                t = f"primary_conninfo = 'host=db1 password={v} sslmode=require'\nport = 5432\n"
                self.limpo(t, "conf", a, *([b] if b in v else []))
        s = self.limpo(f"primary_conninfo = 'host=db1 password={a} sslmode=require'\n", "conf", a)
        self.assertIn(f"'host=db1 password={R} sslmode=require'", s)

    def test_conf_sem_igual_e_continuacao(self):
        a, b = seg("c1", 9), seg("c2", 9)
        self.limpo(f"password_secret {a}\n", "conf", a)
        s = self.limpo(f"password_secret = {a}\\\n   {b}\nporta = 1\n", "conf", a, b)
        self.assertIn("\nporta = 1\n", s)
        self.limpo(f"password_secret = {a} # {b}\n", "conf", a, b)
        self.limpo(f'host all all 10.0.0.0/8 ldap ldapbindpasswd="{a} {b}"\n', "conf", a, b)
        self.assertIn("0.0.0.0/0 password", self.limpo("host all all 0.0.0.0/0 password\n", "conf"))


class TestGeral(Base):
    def test_comentario_com_segredo(self):
        v = seg("com", 9)
        for linha in (f"# password = {v}", f"#senha antiga {v}", f"# http://ana:{v}@h/", f"# ENC {v}",
                      f"# {longo(40)}"):
            for formato in ("yaml", "conf"):
                s = self.limpo(f"{linha}\n\n# porta padrao\n", formato, linha[2:])
                self.assertIn("# porta padrao\n", s)
        self.limpo(f"porta = 1  # senha {v}\n", "conf", v)
        self.limpo(f"# password: |\n#   {v}\nporta: 1\n", "yaml", v)
        self.limpo(forti(f"# password {v}"), "fortigate", v)

    def test_valor_repetido_em_outra_chave_falha(self):
        v = seg("rep", 9)
        e = self.falha(f"password_secret = {v}\nporta = 1\nnode_name = no-{v}\n", "conf", 3)
        self.assertNotIn(v, str(e))
        self.falha(f"a:\n  password: {v}\n  nome: {v}\n", "yaml", 3)
        self.falha(forti(f'    set passwd "{v}\\"x"', f"    set alias '{v}\"x'"), "fortigate", 4)

    def test_configuracao_comum_preservada(self):
        self.igual(forti("    set admin-sport 8443", "    set admin-https-ssl-versions tlsv1-2 tlsv1-3",
                         '    set hostname "fw-exemplo"', "    set strong-crypto enable", "    unset alias",
                         '    set comments "acesso da matriz"'), "fortigate")
        self.igual("security:\n  authorization: enabled\nnet:\n  port: 27017\n  bindIp: 127.0.0.1,192.0.2.10\n  tls:\n    mode: requireTLS\n"
                   "    certificateKeyFile: /etc/ssl/exemplo/servidores/mongodb/producao.pem\n"
                   "roles: [leitura, escrita]\nenabled_ciphers:\n  - \"TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384\"\n"
                   "vazio: {}\nmsg: |\n  linha um\n  linha dois\n", "yaml")
        self.igual("listen_addresses = 'localhost'  # interfaces\nport = 5432\nssl_min_protocol_version = 'TLSv1.2'\n"
                   "ssl_ciphers = 'HIGH:!PSK:!aNULL'\ninclude_dir 'conf.d'\n"
                   "ssl_key_file = '/etc/ssl/exemplo/servidores/postgresql/producao.key'\n", "conf")

    def test_caminho_com_segmento_longo_sai(self):
        v = longo(40)
        self.limpo(f"data_dir = /var/lib/{v}\n", "conf", v)

    def test_valor_nao_secreto_fica(self):
        self.igual(forti("    set save-password enable", "    set password-renewal disable",
                         "    set save-password enable"), "fortigate")
        self.igual("password_encryption = scram-sha-256\n"
                   "#password_encryption = md5\nssl_passphrase_command = ''\n", "conf")
        self.igual('a:\n  use_password: true\n  password: ""\n', "yaml")

    def test_algoritmo_nao_trava_a_conferencia(self):
        s = self.limpo("p.password.hashing.algorithm: bcrypt\np.password.hashing.bcrypt.rounds: 12\n", "yaml")
        self.assertIn(f"algorithm: {R}", s)

    def test_crlf_bom_e_controle(self):
        v = seg("crlf", 9)
        s = self.limpo(f"\ufeffpassword: |\r\n  {v}\r\nporta: 1\r\n", "yaml", v)
        self.assertEqual(s, f"{MARCA}\npassword: {R}\nporta: 1\n")
        for c in ("\u2028", "\x85", "\x00", "\u200b", "\r"):
            self.falha(f"porta: 1\nx: a{c}b\n", "yaml", 2)

    def test_pem_solto_e_sem_fim(self):
        self.limpo("a: 1\n# " + "\n# ".join(pem()) + "\n", "yaml", *pem())
        self.falha("a: 1\nb: |\n  " + "\n  ".join(pem()[:-1]) + "\n", "yaml", 3)

    def test_segredo_ao_lado(self):
        v = seg("lado", 9)
        self.assertIn("password: true  # <REM", self.limpo(f"password: true  # era {v}\n", "yaml", v))
        self.assertIn("scram-sha-256 # <REM", self.limpo(f"password_encryption = scram-sha-256 # {v}\n", "conf", v))
        self.assertIn("\n#porta: 1\n", self.limpo(f"#password:\n#  {v}\n\n#porta: 1\n", "yaml", v))
        self.limpo(f"a = b; password {v}\n", "conf", v)
        self.falha(f"password: |\n{v}: x\n", "yaml", 1)

    def test_limpar_duas_vezes(self):
        s, _ = limpar(f"password_secret = {seg('x')}\nporta = 1\n", "conf")
        self.assertEqual(limpar(s, "conf"), (f"{MARCA}\n{s}", 0))


class TestRodada1(Base):
    """Achados da revisao independente."""

    def test_c1_comando_no_fortigate(self):
        v = seg("cmd", 9)
        for config, linha in (
                ("system auto-script", f'set script "execute backup config ftp cfg.conf 10.0.0.9 bkp {v}"'),
                ("system auto-script", f'set script "config system global\nend\nexecute backup x {v}"'),
                ("system automation-action", f'set script "execute x {v}"'),
                ("system alias", f'set command "execute ssh-x {v}"'),
                ("switch-controller custom-command", f"set command 'snmp x {v}'")):
            with self.subTest(config + linha[:30]):
                s = self.limpo(forti("    " + linha, config=config), "fortigate", v)
                self.assertIn(f"{linha.split()[1]} {R}\n", s)

    def test_c1_comando_em_conf(self):
        v = seg("cmd", 9)
        for chave in ("archive_command", "restore_command", "archive_cleanup_command", "recovery_end_command",
                      "ssl_passphrase_command", "backup_script", "cmd"):
            for cmd in (f"sshpass -p {v} scp %p h:/x", f"sshpass -p{v} x", f"openssl enc -k {v}", f"lftp -u bkp,{v} h",
                        f"smbclient -U bkp%{v} h", f"redis-cli -a {v}", f'curl -H "X-Api: {v}" h'):
                self.assertIn(f"{chave} = {R}\n", self.limpo(f"{chave} = '{cmd}'\n", "conf", v))
        self.limpo(f"archive_command = 'a \\\n -k {v}'\n", "conf", v)
        self.limpo(f"#archive_command = 'x -k {v}'\n", "conf", v)
        self.limpo(f"x = 'COPY t FROM PROGRAM ''x -k {v}'' '\n", "conf", v)
        self.igual("archive_command = ''\n#restore_command = ''\t\t# comando do restore\n", "conf")

    def test_c1_comando_em_yaml(self):
        v = seg("cmd", 9)
        for t in (f'net:\n  tls:\n    x:\n      __exec: "x -k {v}"\n      type: string\n',
                  f"a:\n  command: |\n    x\n    -a {v}\n", f"command:\n  - x\n  - -a\n  - {v}\n",
                  f'command: ["x", "-a", "{v}"]\n', f"script:\n- x -a {v}\n", f"a:\n  entrypoint: x -a {v}\n",
                  f'x:\n  __rest: "https://h/{v}"\n'):
            with self.subTest(t[:14]):
                self.limpo(t, "yaml", v)
        self.igual("script.painless.regex.enabled: limited\nscript:\n  allowed_types: inline\n", "yaml")

    def test_c1_senha_do_comando_repetida_falha(self):
        v = "Tr0ub" + "4dor"
        self.falha(f"archive_command = 'x -k {v}'\nnode = {v}\n", "conf", 2)

    def test_c2_valor_em_bloco_de_credencial(self):
        v = seg("form", 9)
        for config, chave in (("form-data", "value"), ("http-headers", "value"), ("cookies", "value"),
                              ("headers", "content"), ("icap-headers", "content"), ("header-group", "header")):
            with self.subTest(config):
                t = forti('    edit "campo"', f'        set {chave} "{v}"', "    next", config=config)
                self.limpo(t, "fortigate", v)
        self.limpo(forti('    edit "senha"', f'        set value "{v}"', "    next", config="outro"), "fortigate", v)
        self.limpo(forti(f'    set additional-params "u=1&x={v}"'), "fortigate", v)
        self.igual(forti("    edit 1", "        set code 43", '        set value "0104"', "    next", config="options"),
                   "fortigate")

    def test_i3_opensearch_em_cluster(self):
        self.igual('cluster.name: logs\nnode.name: no-exemplo-1\nnetwork.host: no-exemplo-1\nhttp.port: 9200\n'
                   'discovery.seed_hosts: ["no-exemplo-1", "no-exemplo-2", "no-exemplo-3"]\n'
                   'discovery.seed_providers: file\n'
                   'cluster.initial_cluster_manager_nodes: ["no-exemplo-1", "no-exemplo-2"]\n', "yaml")
        self.igual("discovery:\n  seed_hosts:\n    - no-exemplo-1\nnode:\n  name: no-exemplo-1\n", "yaml")
        v = seg("totp", 9)
        self.limpo(f"seed: {v}\n", "yaml", v)

    def test_i4_nome_de_opcao_longo(self):
        nomes = ("allowConnectionsWithoutCertificates", "ldapUserCacheInvalidationInterval",
                 "maxTransactionLockRequestTimeoutMillis", "initialSyncIndexBuildMemoryMaxMB",
                 "changeStreamPreImagesSamplePointsPerUUID", "tlsX509ExpirationWarningThresholdDays")
        self.igual("".join(f"{n}: 1\n" for n in nomes), "yaml")
        self.igual(f"net.tls.{nomes[0]}: false\n#  {nomes[1]}: 30\nsetParameter: {{{nomes[2]}: 5}}\n", "yaml")
        self.falha(f"a: 1\n{longo(40)}: 1\n", "yaml", 2)

    def test_i5_palavra_depois_de_termo_e_conferida(self):
        v = "correct" + "horse"
        self.falha(f"x = usuario password {v}\nnode = {v}\n", "conf", 2)
        self.falha(f"x = basic {v}\nnode = {v}\n", "conf", 2)
        self.falha(f"x = usuario password {v}\nnode = no-{v}-1\n", "conf", 2)
        self.falha(f"# password {v}\nnode = {v}\n", "conf", 2)
        self.falha(forti(f'    set x "usuario password {v}"', f'    set alias "{v}"'), "fortigate", 4)

    def test_i5_palavra_comum_em_comentario_sai_sem_travar(self):
        t = ("# valida against o servidor\nauth:\n  description: Authenticate via HTTP Basic against the database\n"
             "  nome: x  # roda against y\nagainst_x: 1\n")
        s = self.limpo(t, "yaml", "valida against", "roda against")
        self.assertIn(f"  nome: x  # {R}\nagainst_x: 1\n", s)

    def test_i6_comentario_seguinte(self):
        v = seg("prox", 9)
        for formato, fim in (("conf", "a = 1\n"), ("yaml", "a: 1\n")):
            for cab in ("# senha do repl:", "# senha do repl", "#token ="):
                with self.subTest(formato + cab):
                    s = self.limpo(f"{cab}\n# usuario repl\n# {v}\n{fim}# fica\n", formato, v)
                    self.assertTrue(s.endswith(fim + "# fica\n"))

    def test_i7_cabecalho_challenge_e_jwt(self):
        v = seg("i7", 8)
        for linha in (f'set headers "X-Api:{v}"', f'set scep-url "http://h.test/scep?challenge={v}"',
                      f'set resource "https://h.test/lista?x={v}1a"'):
            with self.subTest(linha[:12]):
                self.limpo(forti("    " + linha), "fortigate", v)
        self.limpo(f"app.jwt = {v}\n", "conf", v)
        self.limpo(f"app:\n  jwt: {v}\n", "yaml", v)
        self.igual("jwt:\n  jwt_header: X-Nome\n", "yaml")

    def test_m8_acao_do_opensearch(self):
        self.igual("a:\n  allowed_actions:\n    - 'cluster:admin/opensearch/notifications/configs/get'\n"
                   '    - "indices:admin/plugins/replication/index/setup/validate"\n'
                   "  b: ['cluster:admin/opendistro/alerting/destination/email_account/search']\n", "yaml")
        v = longo(40)
        self.limpo(f"a: cluster:{v}\n", "yaml", v)

    def test_m9_numero_em_chave_de_politica(self):
        self.igual(forti("    set reuse-password-limit 5"), "fortigate")
        self.igual("plugins.security.restapi.password_min_length: 12\n"
                   "plugins.security.password.hashing.bcrypt.rounds: 12\n", "yaml")
        self.igual("hash_mem_multiplier = 2.0\n", "conf")
        self.limpo("password_min_length: Ab1234\npassword: 123456\n", "yaml", "Ab1234", "123456")

    def test_exports_comuns_passam(self):
        exports = {
            "fortigate": forti('    set hostname "fw-exemplo"') + forti(
                "    edit 1", '        set name "saida"', '        set srcintf "lan"', "        set action accept",
                "    next", config="firewall policy") + forti("    edit 1", '        set name "public"', "    next",
                                                              config="system snmp community"),
            "yaml": "storage:\n  dbPath: /var/lib/mongodb\nsystemLog:\n  destination: file\nnet:\n  port: 27017\n"
                    "  bindIp: no-1\nsecurity:\n  authorization: enabled\n  keyFile: /etc/mongo/rs.key\n"
                    "replication:\n  replSetName: rs0\nsetParameter:\n  enableLocalhostAuthBypass: false\n",
            "conf": f"is_leader = true\npassword_secret = {seg('gl', 20)}\nroot_password_sha2 = {longo(64)}\n"
                    f"mongodb_uri = mongodb://graylog:{seg('m')}@no-1:27017,no-2:27017/graylog?replicaSet=rs0\n"
                    f"elasticsearch_hosts = http://admin:{seg('e')}@no-1:9200,http://admin:{seg('e')}@no-2:9200\n"
                    "listen_addresses = 'localhost'\nport = 5432\nshared_buffers = 128MB\nwal_level = replica\n"}
        for formato, t in exports.items():
            with self.subTest(formato):
                limpar(t, formato)


class TestRodada2(Base):
    def test_1_bloco_sai_depois_de_qualquer_termo_suspeito(self):
        v = seg("svc", 9)
        for formato, fim in (("conf", "a = 1\n"), ("yaml", "a: 1\n")):
            for cab in ("# senha do svc trocada em 2024", "# password = abc123", "#password_encryption = md5"):
                with self.subTest(formato + cab):
                    s = self.limpo(f"{cab}\n# {v}\n{fim}# fica\n", formato, v)
                    self.assertTrue(s.endswith(fim + "# fica\n"))

    def test_3_auth_string_do_rip(self):
        v = seg("rip", 9)
        self.limpo(forti('    edit "wan1"', f'        set auth-string "{v}"', "    next", config="router rip"),
                   "fortigate", v)

    def test_4_credencial_em_portugues(self):
        v = seg("cred", 9)
        for termo in ("credencial", "credenciais", "Credencial"):
            with self.subTest(termo):
                self.limpo(f"a = 1 # {termo} {v}\n", "conf", v)
                self.limpo(f"{termo}_x = {v}\n", "conf", v)
                self.limpo(forti(f'    set comments "{termo} do site {v}"'), "fortigate", v)

    def test_5_nome_do_replica_set_fica(self):
        v = seg("rs", 9)
        s = self.limpo(f"mongodb_uri = mongodb://ana:{v}@h1,h2/db?replicaSet=rsgray2024&x={v}\n", "conf", v)
        self.assertIn("/db?replicaSet=rsgray2024&x=", s)


class TestCli(Base):
    def rodar(self, conteudo, formato="conf", saida=None):
        with tempfile.TemporaryDirectory() as d:
            ent, sai = Path(d, "entrada"), Path(d, saida or "saida")
            ent.write_bytes(conteudo if isinstance(conteudo, bytes) else conteudo.encode())
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = main(["--formato", formato, str(ent), str(sai)])
            novo = sai.read_text() if sai.exists() and sai != ent else None
            modo = sai.stat().st_mode & 0o777 if sai.exists() else None
            return rc, novo, modo, out.getvalue(), err.getvalue(), ent.read_bytes()

    def test_formato_errado_nao_grava(self):
        casos = {"conf": "port = 1\n", "yaml": "a:\n  b: 1\n", "fortigate": forti("    set password x")}
        for dono, texto in casos.items():
            for formato in casos:
                if formato != dono:
                    with self.subTest(f"{dono} como {formato}"):
                        rc, novo, _, out, err, _ = self.rodar(texto, formato)
                        self.assertEqual((rc, novo, out), (1, None, ""))
                        self.assertRegex(err, r"linha \d+")

    def test_nao_sobrescreve(self):
        rc, _, _, out, _, ent = self.rodar("port = 1\n", saida="entrada")
        self.assertEqual((rc, out, ent), (1, "", b"port = 1\n"))
        with tempfile.TemporaryDirectory() as d:
            ent, sai, alvo = Path(d, "e"), Path(d, "s"), Path(d, "alvo")
            ent.write_text("port = 1\n")
            for preparar in (lambda: sai.write_text("antigo"), lambda: (sai.unlink(), sai.symlink_to(alvo))):
                preparar()
                with contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(main(["--formato", "conf", str(ent), str(sai)]), 1)
            self.assertFalse(alvo.exists())

    def test_marca_e_modo(self):
        antes = os.umask(0)
        try:
            rc, novo, modo, out, err, _ = self.rodar(f"password_secret = {seg('m')}\nport = 1\n")
        finally:
            os.umask(antes)
        self.assertEqual((rc, modo, err), (0, 0o600, ""))
        self.assertEqual(novo.split("\n")[0], MARCA)
        self.assertEqual(out, "1 valores removidos em 1 linhas\n")

    def test_saida_e_erro_sem_valor(self):
        v = seg("cli", 10)
        casos = [("conf", f"password_secret = {v}\n"), ("conf", f"password_secret = {v}\nx = {v}\n"),
                 ("conf", f"{{{v}}}\n"), ("yaml", f"a: {{password: {v}}}\n"), ("yaml", f"password: '{v}\n"),
                 ("fortigate", forti(f'    set passwd "{v}')), ("fortigate", forti(f"    {v}")),
                 ("conf", b"a = \xff\n" + v.encode())]
        for formato, texto in casos:
            rc, novo, _, out, err, _ = self.rodar(texto, formato)
            self.assertNotIn(v, out + err + (novo or ""))
            self.assertEqual(rc == 0, novo is not None)
            self.assertNotIn("Traceback", err)

    def test_erro_inesperado_sem_conteudo(self):
        v = seg("int", 10)
        original = limpar_export.limpar
        limpar_export.limpar = lambda *a: (_ for _ in ()).throw(KeyError(v))
        try:
            rc, novo, _, out, err, _ = self.rodar("port = 1\n")
        finally:
            limpar_export.limpar = original
        self.assertEqual((rc, novo), (1, None))
        self.assertNotIn(v, out + err)


class TestTabelaDeMotivos(unittest.TestCase):
    def test_toda_mensagem_tem_orientacao(self):
        fonte = Path(limpar_export.__file__).read_text(encoding="utf-8")
        mensagens = {no.args[1].value.split(";")[0] for no in ast.walk(ast.parse(fonte))
                     if isinstance(no, ast.Call) and getattr(no.func, "id", "") == "FormatoInvalido"}
        self.assertGreater(len(mensagens), 15)
        skill = (RAIZ / "skills" / "hardening-infra" / "SKILL.md").read_text(encoding="utf-8")
        tabela = skill.split("| Motivo da falha |")[1].split("\n\n")[0]
        for m in sorted(mensagens | {"a saída já existe ou é a própria entrada", "arquivo: ", "erro interno"}):
            with self.subTest(mensagem=m):
                self.assertIn(m, tabela)
        self.assertIn("Sai com 2", skill)


if __name__ == "__main__":
    unittest.main()
