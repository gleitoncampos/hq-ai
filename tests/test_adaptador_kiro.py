import json
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
sys.path.insert(0, str(RAIZ))
import esquema  # noqa: E402
from adaptadores import kiro  # noqa: E402


def ag(capacidades=(), despacha=(), skills=(), sob_demanda=()):
    return esquema.Agente(caminho=Path("infra/heroi-a.md"), nome="heroi-a", dominio="infra", papel="chefe",
                          descricao='x "y". NÃO use para z.', nivel="medio", capacidades=list(capacidades),
                          despacha=list(despacha), skills=list(skills), skills_sob_demanda=list(sob_demanda),
                          corpo="corpo \"\"\" fim\n")


class TestAdaptadorKiro(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saida = Path(tempfile.mkdtemp())
        cls.agentes = esquema.carregar_todos(RAIZ / "agentes")
        kiro.gerar(cls.agentes, RAIZ / "skills", cls.saida)
        cls.dir = cls.saida / ".kiro/agents"

    def test_25_json_com_prompt(self):
        arquivos = list(self.dir.glob("*.json"))
        self.assertEqual(len(arquivos), 25)
        for p in arquivos:
            d = json.loads(p.read_text())
            self.assertEqual(d["name"], p.stem)
            self.assertTrue(d["description"])
            self.assertEqual(d["prompt"], f"file://./prompts/{p.stem}.md")
            self.assertTrue((self.dir / "prompts" / f"{p.stem}.md").is_file())

    def test_instancia_de_si(self):
        for nome in ("ben-urich", "daredevil"):
            d = json.loads((self.dir / f"{nome}.json").read_text())
            with self.subTest(agente=nome):
                self.assertIn({"capability": "subagent", "match": [nome], "effect": "allow"},
                              d["permissions"]["rules"])
        bu = json.loads((self.dir / "ben-urich.json").read_text())["tools"]
        dd = json.loads((self.dir / "daredevil.json").read_text())["tools"]
        self.assertIn("web", bu)
        self.assertNotIn("shell", bu)
        for t in ("web", "shell", "write"):
            self.assertNotIn(t, dd)

    def test_corpo_no_prompt(self):
        a = next(x for x in self.agentes if x.nome == "iron-man")
        self.assertEqual((self.dir / "prompts/iron-man.md").read_text(), a.corpo)

    def test_tools(self):
        d = kiro.agente_json(ag(["leitura", "escrita", "shell", "rede", "despacho", "conector:tracker"], ["heroi-b"]))
        self.assertEqual(d["tools"], ["read", "write", "shell", "web", "subagent/heroi-b"])
        self.assertEqual(kiro.agente_json(ag(["leitura"]))["tools"], ["read"])

    def test_permissions(self):
        d = kiro.agente_json(ag(["leitura", "despacho"], ["heroi-b", "heroi-c"]))
        self.assertEqual(d["permissions"]["rules"], [
            {"capability": "skill", "effect": "allow"},
            {"capability": "subagent", "match": ["heroi-b", "heroi-c"], "effect": "allow"},
        ])
        self.assertEqual(kiro.agente_json(ag(["leitura"]))["permissions"]["rules"],
                         [{"capability": "skill", "effect": "allow"}])

    def test_resources_fixas_e_terceiro_sob_demanda(self):
        d = kiro.agente_json(ag(skills=["caveman", "propria"], sob_demanda=["terraform-skill", "outra", "caveman"]),
                             terceiros={"caveman", "terraform-skill"})
        self.assertEqual(d["resources"], ["skill://~/.agents/skills/caveman/SKILL.md",
                                          "skill://.kiro/skills/propria/SKILL.md",
                                          "skill://~/.agents/skills/terraform-skill/SKILL.md"])

    def test_resources_existem(self):
        deps = esquema.dependencias(RAIZ)
        for p in self.dir.glob("*.json"):
            for r in json.loads(p.read_text())["resources"]:
                caminho = r.removeprefix("skill://")
                if caminho.startswith("~/.agents/skills/"):
                    self.assertIn(Path(caminho).parent.name, deps, r)
                else:
                    self.assertTrue(caminho.startswith(".kiro/skills/"), r)
                    self.assertTrue((self.saida / caminho).is_file(), r)

    def test_skills_roteamento_agents_md(self):
        nomes = {p.parent.name for p in (self.saida / ".kiro/skills").glob("*/SKILL.md")}
        self.assertEqual(nomes, {p.parent.name for p in (RAIZ / "skills").glob("*/SKILL.md")})
        self.assertTrue((self.saida / "ROTEAMENTO.md").is_file())
        self.assertIn(".kiro/agents", (self.saida / "AGENTS.md").read_text())


if __name__ == "__main__":
    unittest.main()
