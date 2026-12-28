import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
sys.path.insert(0, str(RAIZ))
import esquema  # noqa: E402
from adaptadores import codex  # noqa: E402


def ag(capacidades=(), nivel="medio"):
    return esquema.Agente(caminho=Path("infra/heroi-a.md"), nome="heroi-a", dominio="infra", papel="apoio",
                          descricao='x "y". NÃO use para z.', nivel=nivel, capacidades=list(capacidades),
                          corpo="linha '''\ncorpo \"\"\" fim\n")


class TestAdaptadorCodex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saida = Path(tempfile.mkdtemp())
        codex.gerar(esquema.carregar_todos(RAIZ / "agentes"), RAIZ / "skills", cls.saida)

    def test_51_arquivos(self):
        self.assertEqual(len(list((self.saida / ".codex/agents").glob("*.toml"))), 51)

    def test_toml_valido(self):
        for p in (self.saida / ".codex/agents").glob("*.toml"):
            d = tomllib.loads(p.read_text())
            self.assertEqual(d["name"], p.stem)
            self.assertTrue(d["description"] and d["developer_instructions"])

    def test_aspas_no_corpo(self):
        d = tomllib.loads(codex.agente_toml(ag()))
        self.assertEqual(d["developer_instructions"], "linha '''\ncorpo \"\"\" fim\n")
        self.assertEqual(d["description"], 'x "y". NÃO use para z.')

    def test_sandbox_leitura(self):
        self.assertEqual(tomllib.loads(codex.agente_toml(ag(["leitura"])))["sandbox_mode"], "read-only")
        self.assertEqual(tomllib.loads(codex.agente_toml(ag(["leitura", "rede"])))["sandbox_mode"], "read-only")
        self.assertEqual(tomllib.loads(codex.agente_toml(ag(["leitura", "shell"])))["sandbox_mode"], "workspace-write")
        self.assertEqual(tomllib.loads(codex.agente_toml(ag(["escrita"])))["sandbox_mode"], "workspace-write")

    def test_effort(self):
        for nivel, e in (("rapido", "low"), ("medio", "medium"), ("forte", "high")):
            self.assertEqual(tomllib.loads(codex.agente_toml(ag(nivel=nivel)))["model_reasoning_effort"], e)

    def test_skills_e_agents_md(self):
        nomes = {p.parent.name for p in (self.saida / ".agents/skills").glob("*/SKILL.md")}
        self.assertEqual(nomes, {p.parent.name for p in (RAIZ / "skills").glob("*/SKILL.md")})
        self.assertIn("ROTEAMENTO.md", (self.saida / "AGENTS.md").read_text())
        self.assertTrue((self.saida / "ROTEAMENTO.md").is_file())
        cfg = tomllib.loads((self.saida / ".codex/config.toml").read_text())
        self.assertGreaterEqual(cfg["agents"]["max_depth"], 2)


if __name__ == "__main__":
    unittest.main()
