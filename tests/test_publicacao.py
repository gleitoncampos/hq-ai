import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


class TestPublicacao(unittest.TestCase):
    def test_licenca_mit(self):
        t = (RAIZ / "LICENSE").read_text(encoding="utf-8")
        self.assertTrue(t.startswith("MIT License"))
        self.assertIn("Copyright (c) 2026 StanLee contributors", t)

    def test_readme_aviso_nao_afiliacao(self):
        t = (RAIZ / "README.md").read_text(encoding="utf-8")
        self.assertIn("## Aviso", t)
        self.assertIn("sem afiliação, endosso ou patrocínio da Marvel Entertainment ou da The Walt Disney Company", t)
        self.assertIn("`stan-lee` e `jack-kirby`", t)

    def test_readme_cita_repositorio(self):
        t = (RAIZ / "README.md").read_text(encoding="utf-8")
        self.assertIn("`hq-ai`", t)

    def test_contributing_gate_publico(self):
        t = (RAIZ / "CONTRIBUTING.md").read_text(encoding="utf-8")
        self.assertIn("python3 -m unittest discover -s tests && python3 scripts/esquema.py && python3 scripts/roteamento.py", t)
        self.assertIn("dependencias.json", t)


if __name__ == "__main__":
    unittest.main()
