import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.test_origens import LICENCAS, RAIZ

sys.path.insert(0, str(RAIZ / "scripts"))
import esquema  # noqa: E402
from dependencias import comando, faltantes, usadas  # noqa: E402

ARQUIVO = RAIZ / "dependencias.json"
DEPS = json.loads(ARQUIVO.read_text(encoding="utf-8")) if ARQUIVO.is_file() else {}


class TestDependencias(unittest.TestCase):
    def test_vinte_e_quatro(self):
        self.assertEqual(len(DEPS), 24)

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


class TestComando(unittest.TestCase):
    def test_comando(self):
        self.assertEqual(comando("caveman", DEPS["caveman"], "kiro"),
                         "npx skills add JuliusBrussee/caveman --skill caveman -g -a kiro-cli -y")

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

    def gerar(self, runtime):
        return subprocess.run(
            [sys.executable, str(RAIZ / "scripts/gerar.py"), "--runtime", runtime, "--saida", str(self.saida)],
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


if __name__ == "__main__":
    unittest.main()
