import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.test_origens import LICENCAS, RAIZ

sys.path.insert(0, str(RAIZ / "scripts"))
import esquema  # noqa: E402
from dependencias import comando, divergentes, faltantes, hash_pasta, usadas  # noqa: E402

ARQUIVO = RAIZ / "dependencias.json"
DEPS = json.loads(ARQUIVO.read_text(encoding="utf-8")) if ARQUIVO.is_file() else {}


class TestDependencias(unittest.TestCase):
    def test_vinte_e_seis(self):
        self.assertEqual(len(DEPS), 26)

    def test_revisadas_tem_commit_e_hash(self):
        novas = {"finding-triage", "threat-modeling", "vuln-research", "firewall-review",
                 "hardening-linux-endpoint-with-cis-benchmark", "hardening-docker-containers-for-production",
                 "deep-research-pro", "adversarial-analysis-pro"}
        self.assertEqual({s for s, d in DEPS.items() if "commit" in d or "sha256" in d}, novas)
        for s in novas:
            self.assertRegex(DEPS[s]["commit"], r"^[0-9a-f]{40}$")
            self.assertRegex(DEPS[s]["sha256"], r"^[0-9a-f]{64}$")

    def test_campos(self):
        self.assertTrue(DEPS, "dependencias.json ausente ou vazio")
        for skill, d in DEPS.items():
            self.assertRegex(d["repo"], r"^[\w.-]+/[\w.-]+$", skill)
            self.assertTrue(d["caminho"], skill)
            self.assertIn(d["licenca"], LICENCAS, skill)

    def test_qaskills_full_depth(self):
        self.assertTrue(DEPS["istqb-test-design-techniques"]["full_depth"])

    def test_caveman(self):
        self.assertEqual(DEPS["caveman"]["repo"], "JuliusBrussee/caveman")


def instalar(home, pasta, skill):
    destino = home / pasta / skill
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "SKILL.md").write_text("x", encoding="utf-8")


def ag(skills=(), sob_demanda=()):
    return esquema.Agente(caminho=Path("infra/a.md"), skills=list(skills), skills_sob_demanda=list(sob_demanda))


class TestPresenca(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.deps = {"beta": {}}

    def test_usadas_so_terceiro_ordenadas_sem_repetir(self):
        agentes = [ag(["beta", "propria"]), ag(["alfa", "beta"])]
        self.assertEqual(usadas(agentes, {"alfa": {}, "beta": {}, "sobra": {}}), ["alfa", "beta"])

    def test_sob_demanda_entra(self):
        self.assertEqual(usadas([ag(sob_demanda=["beta"])], self.deps), ["beta"])

    def test_runtime_olha_pasta_propria(self):
        instalar(self.home, ".agents/skills", "beta")
        self.assertEqual(faltantes([ag(["beta"])], self.deps, "claude", self.home), ["beta"])
        self.assertEqual(faltantes([ag(["beta"])], self.deps, "codex", self.home), [])
        self.assertEqual(faltantes([ag(["beta"])], self.deps, "kiro", self.home), [])

    def test_pasta_sem_skill_md_falta(self):
        (self.home / ".claude/skills/beta").mkdir(parents=True)
        self.assertEqual(faltantes([ag(["beta"])], self.deps, "claude", self.home), ["beta"])


class TestRevisao(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        instalar(self.home, ".claude/skills", "beta")
        self.pasta = self.home / ".claude/skills/beta"
        (self.pasta / "references").mkdir()
        (self.pasta / "references/a.md").write_text("a", encoding="utf-8")

    def test_hash_formato(self):
        def sha(b):
            return hashlib.sha256(b).hexdigest()
        linhas = f"SKILL.md\0{sha(b'x')}\nreferences/a.md\0{sha(b'a')}\n"
        self.assertEqual(hash_pasta(self.pasta), sha(linhas.encode()))

    def test_hash_muda_com_conteudo_e_com_nome(self):
        antes = hash_pasta(self.pasta)
        (self.pasta / "references/a.md").write_text("b", encoding="utf-8")
        self.assertNotEqual(hash_pasta(self.pasta), antes)
        (self.pasta / "references/a.md").write_text("a", encoding="utf-8")
        self.assertEqual(hash_pasta(self.pasta), antes)
        (self.pasta / "references/a.md").rename(self.pasta / "references/b.md")
        self.assertNotEqual(hash_pasta(self.pasta), antes)

    def test_hash_ignora_o_que_nao_e_da_fonte(self):
        antes = hash_pasta(self.pasta)
        (self.pasta / "metadata.json").write_text("{}", encoding="utf-8")
        for d in (".git", "__pycache__"):
            (self.pasta / d).mkdir()
            (self.pasta / d / "x").write_text("x", encoding="utf-8")
        self.assertEqual(hash_pasta(self.pasta), antes)

    def test_hash_segue_symlink(self):
        real = self.home / "real"
        shutil.copytree(self.pasta, real)
        (self.home / "raiz").symlink_to(real)
        self.assertEqual(hash_pasta(self.home / "raiz"), hash_pasta(self.pasta))
        shutil.move(real / "references", self.home / "fora")
        (real / "references").symlink_to(self.home / "fora")
        self.assertEqual(hash_pasta(real), hash_pasta(self.pasta))

    def test_divergentes_so_com_sha256(self):
        def div(dep):
            return divergentes([ag(["beta"])], {"beta": dep}, "claude", self.home)
        self.assertEqual(div({}), [])
        self.assertEqual(div({"sha256": "0" * 64}), ["beta"])
        self.assertEqual(div({"sha256": hash_pasta(self.pasta)}), [])


class TestComando(unittest.TestCase):
    def test_comando(self):
        self.assertEqual(comando("caveman", DEPS["caveman"], "kiro"),
                         "npx skills add JuliusBrussee/caveman --skill caveman -g -a kiro-cli -y")

    def test_comando_fixa_commit(self):
        dep = {"repo": "a/b", "caminho": "c", "licenca": "MIT", "commit": "0" * 40}
        self.assertEqual(comando("x", dep, "claude"),
                         f"npx skills add a/b@{'0' * 40} --skill x -g -a claude-code -y")

    def test_comando_skill_com_espaco(self):
        dep = {"repo": "a/b", "caminho": "c", "licenca": "MIT", "skill": "ISTQB Test Design Techniques"}
        self.assertIn("--skill 'ISTQB Test Design Techniques'", comando("x", dep, "claude"))

    def test_comando_full_depth(self):
        nome = "istqb-test-design-techniques"
        self.assertTrue(comando(nome, DEPS[nome], "claude").endswith(" -y --full-depth"))


class TestGerarExigeInstalacao(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "home"
        self.home.mkdir()
        self.saida = Path(tmp.name) / "dist"

    def gerar(self, runtime, raiz=RAIZ):
        return subprocess.run(
            [sys.executable, str(raiz / "scripts/gerar.py"), "--runtime", runtime, "--saida", str(self.saida)],
            env={**os.environ, "HOME": str(self.home)}, capture_output=True, text=True)

    def test_falta_nao_gera(self):
        r = self.gerar("claude")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("skills de terceiro para claude; instale com:", r.stdout)
        self.assertIn("npx skills add", r.stdout)
        self.assertFalse(self.saida.exists())

    def test_gera_com_tudo_instalado(self):
        nomes = usadas(esquema.carregar_todos(RAIZ / "agentes"), DEPS)
        for runtime, pasta in (("claude", ".claude/skills"), ("kiro", ".agents/skills")):
            for s in nomes:
                instalar(self.home, pasta, s)
            r = self.gerar(runtime)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_gerar_avisa_e_continua(self):
        raiz = Path(self.home.parent) / "repo"
        shutil.copytree(RAIZ, raiz, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
        texto = (raiz / "agentes/infra/colossus.md").read_text(encoding="utf-8")
        (raiz / "agentes/infra/ficticio.md").write_text(
            texto.replace("nome: colossus", "nome: ficticio").replace("  - caveman\n", "  - caveman\n  - vuln-research\n"),
            encoding="utf-8")
        for s in usadas(esquema.carregar_todos(raiz / "agentes"), DEPS):
            instalar(self.home, ".claude/skills", s)
        r = self.gerar("claude", raiz)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        avisos = [l for l in r.stdout.splitlines() if l.startswith("aviso:")]
        revisadas = [s for s in usadas(esquema.carregar_todos(raiz / "agentes"), DEPS) if "commit" in DEPS[s]]
        self.assertIn("vuln-research", revisadas)
        self.assertEqual(avisos, [f"aviso: {s} difere da versão revisada ({DEPS[s]['commit'][:7]}); releia antes de usar"
                                  for s in revisadas])
        self.assertTrue(self.saida.is_dir())


if __name__ == "__main__":
    unittest.main()
