"""Grava uma copia de um export de configuracao sem segredo, hash nem valor cifrado.

Uso: python3 -I limpar_export.py --formato fortigate|yaml|conf ENTRADA SAIDA
Quem roda e a pessoa, antes de qualquer agente ler o arquivo. Stdlib, sem rede.
Imprime so contagens. Falha: sai com 1, nao grava nada e diz so a linha e o motivo.
Na duvida, remove ou falha: configuracao perdida se pede de novo, segredo vazado nao volta.
"""
import argparse
import os
import re
import sys
import unicodedata
from urllib.parse import unquote

MARCA = "# stanlee: export limpo v1"
REMOVIDO = "<REMOVIDO>"
MANTER = {"enable", "disable", "on", "off", "true", "false", "yes", "no", "md5", "scram-sha-256", ""}

# Nome de chave: sem hifen, sublinhado, ponto nem maiuscula, contem um destes...
TERMOS = {"password", "passwd", "passphrase", "secret", "psk", "token", "credential", "privatekey",
          "apikey", "hash", "sha2",
          "pwd", "passcode", "passkey", "accesskey", "sharedkey", "keystring", "keytab", "eabkey",
          "keyinbound", "keyoutbound", "activationcode", "authstring", "senha", "segredo",
          "credencial", "credenciais"}
# ...ou termina assim (`set key`, `server-key`, `signing_key`, `bindpw`)...
RE_FIM = re.compile(r"(?:(?<!by)pass|pw|keys?\d*)$")
# ...ou tem um destes como palavra inteira.
PALAVRAS = {"pass", "pw", "pin", "otp", "seed", "salt", "cak"}
# Ultimo trecho da chave que contem um termo da lista e nao e segredo (OpenSearch).
NAO_SECRETAS = ("seedhosts", "seedproviders", "initialclustermanagernodes", "initialmasternodes")
# Chave de politica: aqui, e so aqui, um valor numerico fica.
NOMINAIS = ("reusepasswordlimit", "passwordminlength", "hashingbcryptrounds", "hashingpbkdf2iterations",
            "hashingpbkdf2length", "hashingargon2iterations", "hashingargon2memory", "hashingargon2length",
            "hashingargon2parallelism", "hashmemmultiplier", "geqoseed")
# Chave que guarda comando: sai o valor inteiro, porque a senha pode vir em qualquer opcao.
RE_COMANDO = re.compile(r"(?:command|cmd|script|program|exec|entrypoint|arg|argument|comando)s?(?:line)?$")
# Chave cujo valor sai pelo nome exato: cabecalho HTTP, JWT, segredo buscado por URL, parametro de login.
EXATAS = {"headers", "httpheaders", "jwt", "rest", "additionalparams"}
# Blocos do FortiGate em que `value`, `content` ou `header` guardam credencial.
RE_BLOCO_CREDENCIAL = re.compile(r"header|form-data|cookie|credential")
# Palavra suspeita em texto livre (comentario, descricao, script, YAML em linha).
RE_SUSPEITA = re.compile(r"passw|passphrase|passcode|passkey|pwd|secret|senha|segredo|psk|token|credential"
                         r"|credencia(?:l|is)"
                         r"|(?:private|api|access|shared)[-_ ]?key", re.I)
RE_SUSPEITA_NOTA = re.compile(RE_SUSPEITA.pattern + r"|\b(?:pw|pass|pin|chave)\b", re.I)
RE_SUSPEITA_SEGUIDA = re.compile(rf"(?:{RE_SUSPEITA.pattern})[\w.-]*\s+(?!{REMOVIDO})(?=[^\s#])", re.I)
# Removidos, mas fora da conferencia final: valor publico, que se repete sem ser segredo.
PUBLICOS = TERMOS | {"public", "private", "bcrypt", "pbkdf2", "argon2", "argon2id", "scrypt", "sha256",
                     "sha384", "sha512", "sha-256", "sha-384", "sha-512", "strong", "very_strong"}
# Chaves da lista que guardam nome ou serie de outro objeto do FortiGate: idem.
REFERENCIAS = {"fortitoken", "passwdpolicy", "passwordpolicy", "mpskprofile"}
TEXTO_LIVRE = {"comment", "comments", "description"}

# Repeticao com teto ({0,80}): sem ele, um valor de megabytes levaria horas.
RE_PEM = re.compile(r"-{4,5} ?BEGIN(.*?)-{4,5} ?END[^-]*-{4,5}", re.S)
RE_PEM_INICIO = re.compile(r"-{4,5} ?BEGIN")
RE_CORRIDO = re.compile(r"[A-Za-z0-9+/_-]{32,}={0,2}")
RE_PALAVRA = re.compile(r"[A-Z]?[a-z]+\d{0,2}|[A-Z]+\d{0,4}|\d{1,4}|")
# Nome de opcao em camelCase com tres palavras ou mais, e acao do OpenSearch (`cluster:admin/...`).
RE_CAMEL = re.compile(r"[A-Za-z][a-z]+(?:[A-Z][a-z]+|X509|[A-Z]{2,4}(?=[A-Z][a-z]|$)){2,}")
RE_ACAO = re.compile(r"(?:(?:^|[/_-])[a-z]{1,20}(?:[A-Z][a-z]{2,20})*\d?)+[/_-]?")
RE_CAMINHO = re.compile(r"/[\w.@%~/-]+")
RE_IDENT = re.compile(r"([A-Za-z_][\w.-]{0,80})([\\\"']*\s*(?:=>|:=|[:=])\s*)")
RE_OPCAO = re.compile(r"((?:\bset\s+|(?<!\S)--?)([A-Za-z_][\w.-]*)\s+)(?=\S)")
RE_ATE_E = re.compile(r"[^\s&#]*")
RE_ATE_PARAMETRO = re.compile(
    r"(?:\\+\s|.)*?(?=(?<!\\)\s+(?:host(?:addr)?|port|dbname|user|ssl\w+|gss\w+|ldap\w+|application_name"
    r"|connect_timeout|target_session_attrs|channel_binding|options|replication|passfile)\s*=|$)", re.S)
RE_CREDENCIAL_URI = re.compile(r"(\w[\w+.-]{0,30}://)((?:(?![\s,;\"']+\w[\w+.-]{0,30}://)[^\n])*)@")
RE_URL = re.compile(
    r"((?:\w[\w+.-]{0,30}://[^\s/\"']+"
    r"|\b[\w-]{1,63}(?:\.[\w-]{1,63}){0,9}\.[A-Za-z]{2,24}(?::\d+)?)/)([^\s\"']+)")
PADROES = [re.compile(p) for p in (
    r"()\bENC\(([^)]*)\)", r"(\bENC\s+)(\S+)",
    r"((?i:\bauthorization)[\\\"']*\s*[:=]\s*[\\\"']*)(?!(?:enabled|disabled)\b)(\S.*)",
    r"((?i:\b(?:bearer|basic))\s+)(\S{6,})",
    r"((?i:\b(?:from|to)\s+program)\s+)(\S.*)",
    r"((?<!\S)(?:-u|--user)[ =]*)([^\s:]+:\S+)",
    r"()(\$\w{1,10}\$[^\s\"']{8,})", r"()(\{(?:S?SHA\d*|S?MD5|CRYPT)\}[^\s\"']+)", r"()(SCRAM-SHA-\d+\$\S+)",
    r"()\b(eyJ[\w-]+\.[\w.-]+)", r"()\b((?:AKIA|ASIA)[A-Z0-9]{16})\b",
    r"()\b((?:gh[a-z]_|github_pat_|glpat-|xox[a-z]-)[\w-]{8,})",
    r"([?&](?:sig|signature|code|auth|key|challenge)=)([^&\s\"']+)",
    r"()((?<![\w/])[^\s:/@\"'<>]{1,256}:[^\s@/]{1,256})(?=@[\w.-])")]

RE_ITEM = re.compile(r"( *)((?:-(?: +|$))*)(.*)$")
RE_CHAVE_YAML = re.compile(r"(\"[^\"\\]*\"|'(?:[^']|'')*'|[^\s\"'#&*!|>%@`\[\]{},?][^\t]*?)(\s*:)(?:(\s+)(.*)|$)$")
RE_CHAVE_CONF = re.compile(r"(\s*)([A-Za-z_][\w.-]*)(\s*=\s*|\s+)(.*)$", re.S)
RE_TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|\'[^\']*\'|\S+', re.S)
RE_SNMP = re.compile(r"\bsnmp[\s-]+comm")


class FormatoInvalido(Exception):
    def __init__(self, linha, motivo):
        super().__init__(f"linha {linha}: {motivo}")
        self.linha, self.motivo = linha, motivo


def _plano(chave):
    return re.sub(r"[\W_]", "", chave).lower()


def chave_comando(chave):
    ultimo = _plano(chave.rpartition(".")[2])
    return bool(RE_COMANDO.search(ultimo))


def chave_exata(chave):
    return _plano(chave.rpartition(".")[2]) in EXATAS


def chave_secreta(chave):
    plano = _plano(chave)
    if plano.endswith(NAO_SECRETAS):
        return False
    palavras = {p.lower() for p in re.findall(r"[A-Z]?[a-z]+|[A-Z]+", chave)}
    return any(t in plano for t in TERMOS) or bool(RE_FIM.search(plano)) or bool(palavras & PALAVRAS)


def _sem_aspas(s):
    s = s.strip()
    return s[1:-1] if len(s) > 1 and s[0] in "\"'" and s[-1] == s[0] else s


def _manter(s):
    s = _sem_aspas(s)
    return s.lower() in MANTER or s == REMOVIDO


def _fica(chave, valor):
    """O valor de uma chave secreta pode ficar?"""
    return _manter(valor) or (_plano(chave).endswith(NOMINAIS)
                              and bool(re.fullmatch(r"\d{1,6}(?:\.\d+)?", _sem_aspas(valor))))


def _cara_de_senha(s):
    return len(s) >= 8 and all(re.search(p, s) for p in ("[a-z]", "[A-Z]", r"\d")) and not re.search(r"[/.]", s)


def _corrido_secreto(s):
    """32 ou mais caracteres seguidos de base64; `_` e `-` entram, salvo se so separam palavras."""
    if not re.search(r"[A-Za-z0-9]", s):
        return False
    partes = re.split(r"[-_]", s)
    return not all(len(p) < 32 and RE_PALAVRA.fullmatch(p) for p in partes)


def _caminho(s):
    return bool(RE_CAMINHO.fullmatch(s)) and not any(
        _corrido_secreto(m) for parte in s.split("/") for m in RE_CORRIDO.findall(parte))


def _fim_do_valor(s, i, url):
    """Onde termina o valor de `chave=` que comeca em i. Aspas mal fechadas: vai ate o fim."""
    m = re.compile(r"\\*(?:''|\"\"|[\"'])").match(s, i)
    if not m:
        # Sem aspas: senha com espaco so termina onde comeca outro parametro de conexao conhecido.
        return (RE_ATE_E if url else RE_ATE_PARAMETRO).match(s, i).end()
    q, fecho = m.group(), r"(?=$|[\s,;&}\])])"
    if len(q) == 1:
        m = re.compile(rf"{q}(?:\\.|{q}{q}|[^{q}\\])*{q}{fecho}", re.S).match(s, i)
    elif q in ("''", '""') and q not in s[m.end():] and re.compile(fecho).match(s, m.end()):
        return m.end()
    else:
        m = re.compile((r"(?<!\\)" if q[0] != "\\" else "") + re.escape(q) + fecho).search(s, m.end())
    return m.end() if m else len(s)


class _Limpeza:
    def __init__(self):
        self.itens = []          # (linha da entrada, texto de saida)
        self.removidos = set()
        self.palavras = set()    # palavra de prosa removida: conferida so em valor e comentario
        self.total = 0
        self.conferir = True     # falso em pagina HTML do FortiGate, cheia de "Password:"

    def emitir(self, linha, texto):
        self.itens.append((linha, texto))

    def guardar(self, valor):
        if not self.conferir:
            return
        for v in (valor, _sem_aspas(valor)):
            for w in (v, re.sub(r"\\(.)", r"\1", v), v.replace("''", "'"), unquote(v)):
                for parte in re.split(rf"\n|{REMOVIDO}", w):
                    for p in (parte.strip(), parte.strip(" \t\"'\\")):
                        if len(p) >= 6 and p.lower() not in PUBLICOS:
                            self.removidos.add(p)

    def tirar(self, *valores):
        self.total += 1
        for v in valores:
            self.guardar(v)
        return REMOVIDO

    def guardar_palavras(self, texto):
        """Palavras soltas ditas depois de um termo suspeito. So letras: pode ser prosa, ver `_prosa`."""
        for p in texto.split() if self.conferir else ():
            p = p.strip("\"'`.,;:()[]{}<>\\")
            if re.fullmatch(r"[A-Za-z]?[a-z]+", p):
                if len(p) >= 6 and p.lower() not in PUBLICOS:
                    self.palavras.add(p)
            else:
                self.guardar(p)

    def tirar_comando(self, valor):
        self._suspeito(valor)
        for p in re.split(r"[\s'\"=,%:]+", valor):
            for q in (p, p.lstrip("-")[1:]):         # `-pSENHA`
                if _cara_de_senha(q):
                    self.guardar(q)
        return self.tirar(valor)

    # --- Texto dentro de um valor que nao e de chave secreta ---

    def _chaves_no_texto(self, s, regex, chave):
        fora, pos, busca = [], 0, 0
        while m := regex.search(s, busca):
            busca = m.end()
            nome = m.group(chave)
            if not (chave_secreta(nome) or chave_comando(nome) or chave_exata(nome)):
                busca = max(m.end(chave), m.start() + 1)
                continue
            if re.compile(rf"{REMOVIDO}(?!\w)").match(s, m.end()):
                continue
            url = "://" in s[:m.start()] and s[m.start() - 1:m.start()] in ("?", "&")
            fim = _fim_do_valor(s, m.end(), url)
            valor = s[m.end():fim]
            if not _manter(valor):
                fora += [s[pos:m.end()], self.tirar(valor)]
                pos = fim
            busca = max(fim, busca)
        return "".join(fora) + s[pos:] if fora else s

    def _padrao(self, m):
        if _manter(m.group(2)):
            return m.group()
        if re.match(r"(?i:basic|bearer)\s", m.group(1)):
            self.guardar_palavras(m.group(2))        # "basic authentication" pode ser prosa
            return m.group(1) + self.tirar()
        return m.group(1) + self.tirar(m.group(2))

    def _uri(self, m):
        usuario, dois, senha = m.group(2).partition(":")
        if m.group(2) == REMOVIDO:
            return m.group()
        # O usuario sai, mas so entra na conferencia sem senha ao lado ou com cara de token:
        # `graylog:...@host/graylog` e o normal, nao um segredo repetido.
        return m.group(1) + self.tirar(senha, *([usuario] if not dois or len(usuario) >= 20 else [])) + "@"

    def _url(self, m):
        base, resto = m.groups()
        if "hook" in m.group().lower():
            valores = [resto] if re.search(r"[A-Z\d]", resto) else []     # `/webhook/endpoint` e so texto
            return m.group() if resto == REMOVIDO else base + self.tirar(*valores)

        def parte(p):
            s = p.group()
            misto = re.search(r"\d", s) and re.search(r"[A-Za-z]", s)
            palavras = all(RE_PALAVRA.fullmatch(x) for x in re.split(r"[-_]", s))
            return self.tirar(s) if misto and not palavras and s != REMOVIDO else s
        caminho, sep, consulta = resto.partition("?")
        consulta = re.sub(r"(?<==)(?<!replicaSet=)[^&=<>]{6,}", parte, consulta)
        return base + re.sub(r"[\w-]{16,}", parte, caminho) + sep + consulta

    def texto(self, s, cifras=False):
        if "@" in s:
            s = RE_CREDENCIAL_URI.sub(self._uri, s)
        if not cifras:           # em `HIGH:!PSK:!aNULL`, PSK nao e chave
            s = self._chaves_no_texto(s, RE_IDENT, 1)
            s = self._chaves_no_texto(s, RE_OPCAO, 2)
        for p in PADROES:
            s = p.sub(self._padrao, s)
        if _caminho(s):
            return s
        s = RE_URL.sub(self._url, s)

        def corrido(m):
            antes, depois = s[max(0, m.start() - 9):m.start()], s[m.end():m.end() + 3]
            acao = re.search(r"\b(?:cluster|indices|internal):$", antes) and RE_ACAO.fullmatch(m.group())
            opcao = RE_CAMEL.fullmatch(m.group()) and re.match(r"[\"']?\s*[:=]", depois)
            if acao or opcao or not _corrido_secreto(m.group()):
                return m.group()
            self.total += 1      # sem conferencia: a regra vale igual em todo o arquivo
            return REMOVIDO
        return RE_CORRIDO.sub(corrido, s)

    def _suspeito(self, s):
        """Diz se o texto traz segredo; guarda os valores achados sem mexer na contagem."""
        antes = self.total
        mudou = self.texto(s) != s
        self.total = antes
        for m in RE_SUSPEITA_SEGUIDA.finditer(s):    # a palavra seguinte, e o que mais parecer senha
            resto = s[m.end():].split()
            self.guardar_palavras(resto[0])
            for p in resto[1:20]:
                if _cara_de_senha(p):
                    self.guardar(p)
        return mudou or bool(RE_SUSPEITA_NOTA.search(s))

    def valor(self, chave, s, lista=False):
        """Valor de chave comum, sem as aspas de fora. `lista`: opcoes do FortiGate, nao texto."""
        if s == REMOVIDO:
            return s
        if "\n" in s:
            junto = re.sub(r"\\?\n\s*", "", s)
            # As duas leituras rodam sempre: cada uma guarda valores para a conferencia.
            if any([self._suspeito(s), self._suspeito(junto)]):
                return self.tirar(s)
            return s
        if _plano(chave) in TEXTO_LIVRE and self._suspeito(s):
            return self.tirar(s)
        novo = self.texto(s, cifras="cipher" in chave.lower())
        if not lista and (m := RE_SUSPEITA_SEGUIDA.search(s)):     # `usuario password abc`, sem `=`
            self.guardar_palavras(s[m.end():].replace(REMOVIDO, " "))
            return self.tirar(*(p for p in s.split() if re.search(r"\d", p)))
        return novo

    def entre_aspas(self, chave, s):
        dentro = _sem_aspas(s)
        if len(dentro) == len(s):
            return self.valor(chave, s)
        return s[0] + self.valor(chave, dentro) + s[0]

    def comentario(self, s):
        """`s` comeca em `#`. Devolve o proprio comentario ou `# <REMOVIDO>`."""
        if s.strip("# \t") == REMOVIDO:
            return s
        mantido = "|".join(re.escape(v) for v in sorted(MANTER) if v)
        resto = re.sub(rf"([\w.-]{{1,80}})\s*[:=]\s*(?:(?:{mantido})|''|\"\")?\s*(?=$|#)", "", s, flags=re.I)
        return f"# {self.tirar()}" if self._suspeito(resto) else s

    def linha_comentario(self, linhas, i):
        """Emite o comentario e, se ele abre um valor em varias linhas, tira as seguintes."""
        n, l = linhas[i]
        recuo = l[:len(l) - len(l.lstrip())]
        novo = self.comentario(l.lstrip())
        self.emitir(n, recuo + novo)
        i += 1
        # A senha pode estar na linha de baixo: `# senha do repl:`, `# password: |`, `# password = abc\\`,
        # aspas que nao fecham. Com termo suspeito, sai sempre o resto do bloco de comentarios.
        abre = re.match(r"\s*#+\s*(?:- +)?[\"']?([\w.-]+)[\"']?\s*[:=]\s*(?:[|>][-+\d]*)?\s*$", l)
        if (RE_SUSPEITA_NOTA.search(l) or abre and chave_secreta(abre.group(1))
                or novo != l.lstrip() and (l.rstrip()[-1] in ":=\\" or l.count('"') % 2)):
            while i < len(linhas) and linhas[i][1].lstrip().startswith("#"):
                nota = linhas[i][1].strip("# \t")
                if len(nota.split()) == 1:
                    self.guardar_palavras(nota)
                self._suspeito(nota)
                self.emitir(linhas[i][0], recuo + (f"# {self.tirar()}" if nota else "#"))
                i += 1
        return i

    def com_comentario(self, chave, valor, cauda):
        """Valor comum seguido de ` # comentario`."""
        novo = self.entre_aspas(chave, valor)
        m = re.match(r"(\s*)(#.*)?$", cauda, re.S)
        if not m.group(2):
            return novo + cauda
        if _sem_aspas(valor) == valor:      # sem aspas, o `#` pode ser parte da senha
            antes = self.total
            junto = self.texto(valor + cauda)
            self.total = antes
            if novo != valor or not junto.startswith(valor):
                return self.tirar(valor + cauda)
        nota = self.comentario(m.group(2))
        return novo + m.group(1) + nota

    def cauda_secreta(self, cauda):
        """Comentario ao lado de chave secreta sai sempre: pode ser o valor antigo."""
        espaco, sinal, nota = cauda.partition("#")
        return cauda if not sinal or nota.strip() == REMOVIDO else f"{espaco}# {self.tirar(nota)}"

    def chave(self, linha, chave):
        antes = self.total
        chave = ".".join("x" if RE_CAMEL.fullmatch(p) else p for p in chave.split("."))
        if self.texto(chave) != chave:
            raise FormatoInvalido(linha, "o nome da chave parece conter segredo")
        self.total = antes

    # --- FortiGate ---

    def fortigate(self, linhas):
        if not any(re.match(r"#config-version=|\s*config\s+\S", l) for _, l in linhas):
            raise FormatoInvalido(1, "sem `#config-version=` nem linha `config`: não é export de FortiGate")
        pilha, i, self.edit = [], 0, ""
        while i < len(linhas):
            n, l = linhas[i]
            if not l.strip():
                self.emitir(n, l)
                i += 1
                continue
            if l.lstrip().startswith("#"):
                i = self.linha_comentario(linhas, i)
                continue
            i, l = self._aspas_forti(linhas, i)
            m = re.match(r"(\s*)(\S+)(.*)$", l, re.S)
            recuo, verbo, resto = m.group(1), m.group(2).lower(), m.group(3)
            if verbo in ("next", "end") and not resto.strip():
                if verbo == "end" and pilha:
                    pilha.pop()
                self.emitir(n, l)
            elif verbo in ("config", "edit") and resto.strip():
                if verbo == "config":
                    pilha.append(resto.strip().lower())
                self.edit = resto if verbo == "edit" else ""
                self.emitir(n, recuo + m.group(2) + self._tokens("", resto))
            elif verbo == "unset" and re.fullmatch(r"\s+[\w.-]+\s*", resto):
                self.emitir(n, l)
            elif verbo in ("set", "append") and (c := re.match(r"(\s+)([\w.-]+)(?:(\s+)(.*))?$", resto, re.S)):
                self._set_forti(n, recuo + m.group(2) + c.group(1), c.group(2), c.group(3) or "",
                                c.group(4) or "", pilha)
            else:
                raise FormatoInvalido(n, "não é linha de export do FortiGate")

    def _aspas_forti(self, linhas, i):
        """Junta as linhas de um valor entre aspas. Aspas fora do lugar: falha."""
        n, partes, aberta = linhas[i][0], [], False
        while i < len(linhas):
            l, j = linhas[i][1], 0
            while j < len(l):
                c = l[j]
                if c == "\\":
                    j += 1
                elif c == '"':
                    aberta = not aberta
                    if not aberta and l[j + 1:j + 2].strip():
                        raise FormatoInvalido(linhas[i][0], "aspas fora do lugar")
                elif c == "'" and not aberta and (j == 0 or l[j - 1].isspace()):
                    j = l.find("'", j + 1)
                    if j < 0 or l[j + 1:j + 2].strip():
                        raise FormatoInvalido(linhas[i][0], "aspas fora do lugar")
                j += 1
            partes.append(l)
            i += 1
            if not aberta:
                return i, "\n".join(partes)
        raise FormatoInvalido(n, "aspas sem fechamento")

    def _tokens(self, chave, resto):
        if "ENC" in RE_TOKEN.findall(resto) and resto.split()[-1] != "ENC":
            return " " + self.tirar(resto.partition("ENC")[2])
        if '"' not in resto and "'" not in resto:
            return self.valor(chave, resto, lista=True)
        return RE_TOKEN.sub(lambda m: self.entre_aspas(chave, m.group()), resto)

    def _set_forti(self, n, inicio, chave, espaco, valor, pilha):
        tokens = RE_TOKEN.findall(valor)
        self.conferir = not any("replacemsg" in p for p in pilha)
        secreta = (chave_secreta(chave) or chave.lower() == "name" and any(RE_SNMP.search(p) for p in pilha)
                   or chave_exata(chave)
                   or chave.lower() in ("value", "content", "header")
                   and any(RE_BLOCO_CREDENCIAL.search(p) for p in pilha)
                   or chave.lower() == "value" and bool(RE_SUSPEITA_NOTA.search(self.edit)))
        if chave_comando(chave) and not all(_manter(t) for t in tokens):
            novo = self.tirar_comando(valor)
        elif not secreta:
            novo = self._tokens(chave, valor).lstrip(" ")
        elif all(_fica(chave, t) for t in tokens):
            novo = valor
        elif _plano(chave) in REFERENCIAS:
            novo = self.tirar()
        else:
            depois = valor.partition("ENC ")[2]
            novo = self.tirar(valor, *[t for t in tokens if t[0] in "\"'"], *([depois] if depois else []))
        if _plano(chave) in ("uri", "url") and any("automation" in p for p in pilha):
            # Destino de webhook: o caminho costuma ser o segredo, mesmo curto.
            novo = re.sub(r"((?:\w+://)?[^\s/\"']+/)([^\s\"']+)",
                          lambda m: m.group() if m.group(2) == REMOVIDO else m.group(1) + self.tirar(m.group(2)), novo)
        self.conferir = True
        self.emitir(n, inicio + chave + espaco + novo)

    # --- YAML ---

    def yaml(self, linhas):
        pilha, i = [], 0                 # (coluna da chave, se ela ou uma acima e secreta)
        self.anterior = ""
        while i < len(linhas):
            n, l = linhas[i]
            if not l.strip():
                self.emitir(n, l)
                i += 1
                continue
            if l.lstrip(" ").startswith("#"):
                i = self.linha_comentario(linhas, i)
                continue
            if l.rstrip() in ("---", "..."):
                pilha = []
                self.emitir(n, l)
                i += 1
                continue
            l = l.rstrip()
            recuo, tracos, resto = RE_ITEM.match(l).groups()
            if resto.startswith("\t") or re.match(r"-\s", resto):
                raise FormatoInvalido(n, "tabulação na indentação")
            coluna = len(recuo) + len(tracos)
            while pilha and (pilha[-1][0] > len(recuo) or not tracos and pilha[-1][0] == len(recuo)):
                pilha.pop()
            secreta = bool(pilha) and pilha[-1][1]
            m = RE_CHAVE_YAML.match(resto)
            if m:
                bruta = m.group(1)
                if " #" in bruta and bruta[0] not in "\"'":
                    raise FormatoInvalido(n, "comentário no lugar da chave")
                chave = _sem_aspas(bruta)
                self.chave(n, chave)
                filho = next((x.lstrip() for _, x in linhas[i + 1:] if re.match(r"\s*[^\s#]", x)), "")
                # `script:` com chaves dentro e ajuste do OpenSearch; com texto ou lista, e comando.
                if not secreta and chave_comando(chave) and (m.group(4) or filho.startswith("-")
                                                             or not RE_CHAVE_YAML.match(filho)):
                    secreta = "comando"
                secreta = (secreta or chave_secreta(chave)
                           or chave_exata(chave) and _plano(chave.rpartition(".")[2]) != "jwt"
                           or chave.lower() == "value" and bool(RE_SUSPEITA.search(self.anterior)))
                pilha.append((coluna, secreta))
                inicio = recuo + tracos + bruta + m.group(2) + (m.group(3) or "")
                i = self._valor_yaml(linhas, i, inicio, m.group(4) or "", coluna, secreta, chave)
            elif tracos:
                ultimo = len(recuo) + tracos.rstrip().rfind("-")
                i = self._valor_yaml(linhas, i, recuo + tracos, resto, ultimo, secreta, "")
            else:
                raise FormatoInvalido(n, "não é chave, item, comentário nem continuação de YAML")

    @staticmethod
    def _recuo(l):
        return len(l) - len(l.lstrip(" "))

    def _valor_yaml(self, linhas, i, inicio, bruto, pai, secreta, chave):
        """Trata o valor que comeca em `bruto`; o no de cima esta na coluna `pai`. Devolve a proxima linha."""
        n = linhas[i][0]
        props, v = re.match(r"((?:[&!]\S*(?:\s+|$))*)(.*)$", bruto).groups()
        if secreta and v.startswith("*"):
            raise FormatoInvalido(n, "chave secreta aponta para uma âncora; escreva o valor nela")
        if not v or v.startswith("#"):
            self.emitir(n, inicio + props + (self.comentario(v) if v else ""))
            i += 1
            j = i
            while j < len(linhas) and (not linhas[j][1].strip() or linhas[j][1].lstrip(" ").startswith("#")):
                j += 1
            if j == len(linhas):
                return i
            recuo, tracos, resto = RE_ITEM.match(linhas[j][1].rstrip()).groups()
            if len(recuo) <= pai or tracos or resto.startswith("\t") or RE_CHAVE_YAML.match(resto):
                return i
            while i < j:
                if linhas[i][1].strip():
                    i = self.linha_comentario(linhas, i)
                else:
                    self.emitir(*linhas[i])
                    i += 1
            return self._valor_yaml(linhas, j, recuo, resto, pai, secreta, chave)

        fim, cauda = i + 1, ""
        if v[0] in "|>":
            if not re.fullmatch(r"[|>][-+\d]{0,2}(?:\s+#.*)?", v):
                raise FormatoInvalido(n, "bloco de YAML malformado")
            while fim < len(linhas) and (not linhas[fim][1].strip() or self._recuo(linhas[fim][1]) > pai):
                fim += 1
            corpo = "\n".join(l for _, l in linhas[i + 1:fim])
            sobra = len(corpo) - len(corpo.rstrip("\n"))
            if secreta and not corpo.strip():
                raise FormatoInvalido(n, "bloco vazio em chave secreta")
            if secreta:
                self.emitir(n, inicio + (self.tirar_comando if secreta == "comando" else self.tirar)(corpo))
            elif not corpo.strip() or self.valor(chave, corpo + "\n") == corpo + "\n":
                self.emitir(n, inicio + props + self._cabeca(v))
                for item in linhas[i + 1:fim]:
                    self.emitir(*item)
                return fim
            else:
                self.emitir(n, inicio + REMOVIDO)
            for _ in range(sobra):
                self.emitir(n, "")
            return fim
        if v[0] in "\"'":
            regex = re.compile(r'"(?:\\.|[^"\\])*"' if v[0] == '"' else r"'(?:''|[^'])*'(?!')", re.S)
            partes = [v]
            while not (v[0] in partes[-1] and (m := regex.match("\n".join(partes)))):
                if fim == len(linhas):
                    raise FormatoInvalido(n, "aspas sem fechamento")
                partes.append(linhas[fim][1])
                fim += 1
            valor, cauda = m.group(), "\n".join(partes)[m.end():]
        elif v[0] in "{[":
            return self._fluxo_yaml(linhas, i, inicio + props, v, secreta)
        else:
            if v[0] in "%@`,]}" or re.match(r"[-?:](?:\s|$)", v):
                raise FormatoInvalido(n, "valor de YAML malformado")
            m = re.match(r"(.*?)(\s+#.*)?$", v)
            valor, cauda = m.group(1), m.group(2) or ""
            while not cauda and fim < len(linhas) and (
                    not linhas[fim][1].strip() or self._recuo(linhas[fim][1]) > pai):
                if re.match(r"\s*#", linhas[fim][1]):
                    break
                fim += 1
            while not linhas[fim - 1][1].strip():
                fim -= 1
            valor = "\n".join([valor, *(l for _, l in linhas[i + 1:fim])])
            if re.search(r":(?:\s|$)", valor):
                raise FormatoInvalido(n, "`: ` dentro de um valor sem aspas")
        if not re.fullmatch(r"\s*|\s+#.*", cauda):
            raise FormatoInvalido(linhas[fim - 1][0], "texto depois do valor")
        # `authorization: enabled` e ajuste do MongoDB; com outro valor, e cabecalho HTTP.
        # `jwt:` com chaves dentro tambem e ajuste; com texto, e o proprio token.
        secreta = (secreta or chave.lower() == "authorization" and valor not in ("enabled", "disabled")
                   or chave_exata(chave))
        if secreta == "comando" and not _manter(valor):
            novo = self.tirar_comando(valor)
        elif secreta and not _fica(chave, valor):
            novo = self.tirar(valor, re.sub(r"\\?\n\s*", "", valor))
        elif secreta:
            novo = props + valor + self.cauda_secreta(cauda)
        else:
            novo = props + self.com_comentario(chave, valor, cauda)
        self.anterior = valor
        self.emitir(n, inicio + novo)
        return fim

    def _cabeca(self, v):
        m = re.match(r"(\S+\s*)(#.*)?$", v)
        return m.group(1) + (self.comentario(m.group(2)) if m.group(2) else "")

    def _fluxo_yaml(self, linhas, i, inicio, v, secreta):
        n, fim, partes = linhas[i][0], i + 1, [v]
        while True:
            texto = "\n".join(partes)
            nivel, corte = 0, None
            for m in re.finditer(r'"(?:\\.|[^"\\])*"|(?<![\w])\'(?:\'\'|[^\'])*\'|[\[\]{}]', texto):
                nivel += {"[": 1, "{": 1, "]": -1, "}": -1}.get(m.group(), 0)
                if nivel == 0:
                    corte = m.end()
                    break
            if corte is not None:
                break
            if fim == len(linhas):
                raise FormatoInvalido(n, "YAML em linha sem fechamento")
            partes.append(linhas[fim][1])
            fim += 1
        valor, cauda = texto[:corte], texto[corte:]
        if not re.fullmatch(r"\s*|\s+#.*", cauda):
            raise FormatoInvalido(n, "texto depois do valor")
        dentro = valor[1:-1].strip()
        if secreta == "comando" and dentro:
            self.emitir(n, inicio + self.tirar_comando(valor))
            return fim
        chaves = re.findall(r"([\w.-]{1,80})[\"']?\s*:", dentro)
        if (dentro and secreta or "\\" in dentro or RE_SUSPEITA.search(dentro) or any(
                chave_secreta(c) or chave_comando(c) or chave_exata(c) for c in chaves)
                or "\n" in dentro and self._suspeito(dentro)):
            raise FormatoInvalido(n, "YAML em linha com chave secreta; reescreva em bloco")
        self.anterior = valor
        self.emitir(n, inicio + self.com_comentario("", valor, cauda))
        return fim

    # --- conf ---

    def conf(self, linhas):
        i = 0
        while i < len(linhas):
            n, l = linhas[i]
            if not l.strip():
                self.emitir(n, l)
                i += 1
                continue
            if l.lstrip().startswith("#"):
                i = self.linha_comentario(linhas, i)
                continue
            i += 1
            while re.search(r"(?<!\\)(?:\\\\)*\\$", l) and i < len(linhas):
                l += "\n" + linhas[i][1]
                i += 1
            m = RE_CHAVE_CONF.match(l)
            if not m or m.group(2) in ("config", "edit", "set", "unset", "next", "end"):
                raise FormatoInvalido(n, "não é `chave = valor` nem `chave valor`")
            recuo, chave, sep, resto = m.groups()
            self.chave(n, chave)
            q = re.match(r"('(?:''|\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\")(\s*(?:#.*)?)$", resto, re.S)
            q = q or re.match(r"(.*?)((?:(?:^|\s+)#.*)?)$", resto, re.S)
            valor, cauda = q.groups()
            secreta = chave_secreta(chave) or chave_exata(chave)
            if chave_comando(chave) and not _manter(valor):
                novo = self.tirar_comando(resto)
            elif secreta and not _fica(chave, valor):
                novo = self.tirar(resto, valor, re.sub(r"\\\n\s*", "", resto))
            elif secreta:
                novo = valor + self.cauda_secreta(cauda)
            else:
                novo = self.com_comentario(chave, valor, cauda)
            self.emitir(n, recuo + chave + sep + novo)

    def _prosa(self):
        """Palavra de prosa removida que reaparece: tira o comentario ou a descricao; em outro valor, falha."""
        if not self.palavras:
            return
        regex = re.compile(rf"(?<![A-Za-z])(?:{'|'.join(sorted(self.palavras))})(?![A-Za-z])")
        inicio = re.compile(r"\s*(?:- +)*(?:[^\s:#][^:#]*?:(?:\s+|$))?" if self.formato == "yaml" else
                            r"\s*(?:edit|(?:(?:set|append)\s+)?[\w.-]+)(?:\s*=\s*|\s+)")
        for i, (n, t) in enumerate(self.itens):
            if not regex.search(t) or self.formato == "fortigate" and re.match(r"\s*(?:config|unset)\s", t):
                continue
            recuo = t[:len(t) - len(t.lstrip())]
            m = inicio.match(t)
            corte = m.end() if m else len(recuo)
            nota = re.search(r"\s#", t[corte:])
            if t.lstrip().startswith("#"):
                self.itens[i] = (n, f"{recuo}# {self.tirar()}")
            elif not regex.search(t, corte):         # so no nome da chave
                continue
            elif {_plano(x) for x in t[:corte].split()} & TEXTO_LIVRE:
                self.itens[i] = (n, t[:corte] + self.tirar())
            elif nota and not regex.search(t[:corte + nota.start()], corte) \
                    and not t[corte:corte + nota.start()].count("'") % 2 \
                    and not t[corte:corte + nota.start()].count('"') % 2:
                self.itens[i] = (n, f"{t[:corte + nota.start() + 1]}# {self.tirar()}")
            else:
                raise FormatoInvalido(n, "a linha repete um valor removido em outro ponto")

    def conferencia(self):
        self._prosa()
        texto = "\n".join(t for _, t in self.itens)
        inicios = {}
        for v in self.removidos:
            inicios.setdefault(v[:6], []).append(v)
        for i in range(len(texto) - 5):          # uma passada so, com qualquer numero de valores
            if any(texto.startswith(v, i) for v in inicios.get(texto[i:i + 6], ())):
                pos = i
                for n, t in self.itens:
                    pos -= len(t) + 1
                    if pos < 0:
                        raise FormatoInvalido(n, "a linha repete um valor removido em outro ponto")
        return texto


def _preparar(limpeza, texto):
    """Linhas numeradas, sem BOM nem CRLF, com cada bloco PEM trocado por um marcador."""
    texto = texto.removeprefix("\ufeff").replace("\r\n", "\n")
    for i, c in enumerate(texto):
        if c not in "\n\t" and unicodedata.category(c) in ("Cc", "Cf", "Zl", "Zp"):
            raise FormatoInvalido(texto.count("\n", 0, i) + 1, "caractere de controle ou invisível")

    def bloco(m):
        if RE_PEM_INICIO.search(m.group(1)):
            raise FormatoInvalido(texto.count("\n", 0, m.start()) + 1, "bloco `-----BEGIN` sem `-----END`")
        corpo = [p.strip("# \t\"'") for p in re.split(r"\n|\\n", m.group(1))[1:]]
        limpeza.tirar(*(p for p in corpo if len(p) < 32))
        return REMOVIDO + "\0" * m.group().count("\n")     # \0 guarda a contagem de linhas
    novo = RE_PEM.sub(bloco, texto)
    if m := RE_PEM_INICIO.search(novo):
        raise FormatoInvalido(re.sub("\0", "\n", novo[:m.start()]).count("\n") + 1,
                              "bloco `-----BEGIN` sem `-----END`")
    linhas, n = [], 1
    for l in novo.split("\n"):
        linhas.append((n, l.replace("\0", "")))
        n += 1 + l.count("\0")
    return linhas


def limpar(texto, formato):
    """Devolve o texto limpo, ja com a marca, e quantos valores sairam."""
    limpeza = _Limpeza()
    limpeza.formato = formato
    linhas = _preparar(limpeza, texto)
    {"fortigate": limpeza.fortigate, "yaml": limpeza.yaml, "conf": limpeza.conf}[formato](linhas)
    return f"{MARCA}\n{limpeza.conferencia()}", limpeza.total


def _ler(caminho):
    with open(caminho, "rb") as f:
        bruto = f.read()
    try:
        return bruto.decode("utf-8")
    except UnicodeDecodeError as e:
        raise FormatoInvalido(bruto.count(b"\n", 0, e.start) + 1, "não é UTF-8; converta o arquivo antes") from None


def _gravar(caminho, texto):
    # O_EXCL recusa arquivo existente, a propria entrada e link simbolico.
    fd = os.open(caminho, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            os.fchmod(f.fileno(), 0o600)
            f.write(texto)
    except BaseException:
        os.unlink(caminho)
        raise


def main(argv=None):
    ap = argparse.ArgumentParser(description="Copia um export de configuração sem os segredos.")
    ap.add_argument("--formato", required=True, choices=("fortigate", "yaml", "conf"))
    ap.add_argument("entrada", metavar="ENTRADA")
    ap.add_argument("saida", metavar="SAIDA")
    a = ap.parse_args(argv)
    try:
        texto, n = limpar(_ler(a.entrada), a.formato)
        _gravar(a.saida, texto)
    except FormatoInvalido as e:
        erro = str(e)
    except FileExistsError:
        erro = "a saída já existe ou é a própria entrada; escolha outro nome"
    except OSError as e:
        erro = f"arquivo: {e.strerror}"
    except Exception as e:       # so o tipo: a mensagem poderia citar o conteudo
        erro = f"erro interno ({type(e).__name__})"
    else:
        print(f"{n} valores removidos em {sum(REMOVIDO in l for l in texto.splitlines())} linhas")
        return 0
    print(f"limpar_export: {erro}. Nada foi gravado.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
