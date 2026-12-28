import json
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LICENCAS = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "CC-BY-4.0", "própria"}
TIPOS = {"neutra-propria"}


def linhas_origens():
    out = []
    for l in (RAIZ / "ORIGENS.md").read_text(encoding="utf-8").splitlines():
        cel = [c.strip().strip("`") for c in l.strip().strip("|").split("|")]
        if len(cel) == 6 and cel[0] not in ("skill", "") and not set(cel[0]) <= {"-"}:
            out.append(dict(zip(("skill", "origem", "sha", "licenca", "tipo", "caminho"), cel)))
    return out


class TestOrigens(unittest.TestCase):
    def test_toda_skill_tem_origem(self):
        no_repo = {p.name for p in (RAIZ / "skills").iterdir() if p.is_dir()}
        em_origens = [l["skill"] for l in linhas_origens()]
        self.assertEqual(len(em_origens), len(set(em_origens)), "skill repetida em ORIGENS.md")
        self.assertEqual(no_repo, set(em_origens))
        for s in no_repo:
            self.assertTrue((RAIZ / "skills" / s / "SKILL.md").is_file(), s)

    def test_licenca_permitida(self):
        for l in linhas_origens():
            self.assertIn(l["licenca"], LICENCAS, l["skill"])
            self.assertIn(l["tipo"], TIPOS, l["skill"])

    def test_skills_rodada2(self):
        tipos = {l["skill"]: l["tipo"] for l in linhas_origens()}
        for skill, tipo in (("identidade-artefatos", "neutra-propria"),
                            ("metodo-onboarding", "neutra-propria")):
            self.assertTrue((RAIZ / "skills" / skill / "SKILL.md").is_file(), skill)
            self.assertEqual(tipos.get(skill), tipo, skill)

    def test_sem_skill_de_terceiro_no_repo(self):
        deps = json.loads((RAIZ / "dependencias.json").read_text(encoding="utf-8"))
        self.assertEqual([s for s in deps if (RAIZ / "skills" / s).exists()], [])
        self.assertFalse((RAIZ / "licencas").exists())

    def test_readme_lista_dependencias(self):
        deps = json.loads((RAIZ / "dependencias.json").read_text(encoding="utf-8"))
        readme = (RAIZ / "README.md").read_text(encoding="utf-8")
        secao = readme.partition("\n## Dependências\n")[2].partition("\n## ")[0]
        self.assertEqual([s for s in deps if f"`{s}`" not in secao], [])


if __name__ == "__main__":
    unittest.main()
