import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import esquema  # noqa: E402

BASE = """---
nome: heroi-teste
dominio: qualidade
papel: apoio
descricao: "Faz teste. Use para X. NÃO use para Y (living-tribunal)."
skills:
  - alfa
capacidades:
  - leitura
despacha: []
nivel: medio
---
Corpo do agente.
"""


class TestEsquema(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        (self.raiz / "skills" / "alfa").mkdir(parents=True)
        (self.raiz / "skills" / "alfa" / "SKILL.md").write_text("x", encoding="utf-8")
        (self.raiz / "agentes" / "qualidade").mkdir(parents=True)
        (self.raiz / "dependencias.json").write_text(
            '{"gama": {"repo": "x/y", "caminho": "gama", "licenca": "MIT"}}', encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def erros(self, texto, nome="heroi-teste"):
        arq = self.raiz / "agentes" / "qualidade" / f"{nome}.md"
        arq.write_text(texto, encoding="utf-8")
        return esquema.validar(esquema.carregar(arq), self.raiz)

    def test_valido(self):
        self.assertEqual(self.erros(BASE), [])

    def test_carregar_campos(self):
        arq = self.raiz / "agentes" / "qualidade" / "heroi-teste.md"
        arq.write_text(BASE, encoding="utf-8")
        a = esquema.carregar(arq)
        self.assertEqual(a.skills, ["alfa"])
        self.assertEqual(a.despacha, [])
        self.assertEqual(a.corpo.strip(), "Corpo do agente.")
        self.assertTrue(a.descricao.startswith("Faz teste."))

    def test_despacha_sem_capacidade(self):
        t = BASE.replace("despacha: []", "despacha:\n  - living-tribunal")
        self.assertTrue(self.erros(t))

    def test_alvo_nativo(self):
        t = BASE.replace("despacha: []", "despacha:\n  - general-purpose").replace(
            "  - leitura", "  - leitura\n  - despacho")
        self.assertEqual(self.erros(t), [])

    def test_skill_inexistente(self):
        self.assertTrue(self.erros(BASE.replace("  - alfa", "  - beta")))

    def test_conector_exige_lacuna(self):
        t = BASE.replace("  - leitura", "  - leitura\n  - conector:calendario")
        self.assertTrue(self.erros(t))
        self.assertEqual(self.erros(t + "\nConector ausente: declarar lacuna.\n"), [])

    def test_descricao_sem_nao_use(self):
        self.assertTrue(self.erros(BASE.replace("NÃO use para Y", "evite Y")))

    def test_nome_igual_arquivo(self):
        self.assertTrue(self.erros(BASE, nome="heroi-outro"))

    def test_capacidade_invalida(self):
        self.assertTrue(self.erros(BASE.replace("  - leitura", "  - teleporte")))

    def test_nivel_invalido(self):
        self.assertTrue(self.erros(BASE.replace("nivel: medio", "nivel: turbo")))

    def test_dominio_diferente_da_pasta(self):
        self.assertTrue(self.erros(BASE.replace("dominio: qualidade", "dominio: dev")))

    def com_corpo(self, corpo, extra=""):
        t = BASE.replace("skills:\n  - alfa\n", "skills: []\n" + extra)
        return t.replace("Corpo do agente.", corpo)

    def test_sob_demanda_opcional(self):
        arq = self.raiz / "agentes" / "qualidade" / "heroi-teste.md"
        arq.write_text(BASE, encoding="utf-8")
        self.assertEqual(esquema.carregar(arq).skills_sob_demanda, [])

    def test_citacao_sem_declarar(self):
        self.assertIn("skill citada sem declarar: alfa", self.erros(self.com_corpo("Use `alfa`.")))

    def test_citacao_declarada_sob_demanda(self):
        t = self.com_corpo("Use `alfa`.", "skills_sob_demanda:\n  - alfa\n")
        self.assertEqual(self.erros(t), [])

    def test_sob_demanda_inexistente(self):
        t = self.com_corpo("Corpo.", "skills_sob_demanda:\n  - beta\n")
        self.assertIn("skill inexistente: beta", self.erros(t))

    def test_citacao_nao_skill_ignorada(self):
        self.assertEqual(self.erros(self.com_corpo("Chame `iron-man` e marque `A CONFIRMAR`.")), [])

    def test_skill_duplicada_nas_duas_listas(self):
        t = BASE.replace("capacidades:", "skills_sob_demanda:\n  - alfa\ncapacidades:")
        self.assertIn("skill em skills e skills_sob_demanda: alfa", self.erros(t))

    def test_dependencia_declarada(self):
        t = BASE.replace("  - alfa", "  - alfa\n  - gama") + "\n**Skill ausente:** pare.\n"
        self.assertEqual(self.erros(t), [])

    def test_terceiro_sem_clausula(self):
        t = BASE.replace("  - alfa", "  - gama")
        self.assertEqual(self.erros(t), ["skill de terceiro sem cláusula 'Skill ausente'"])

    def test_sob_demanda_terceiro_exige_clausula(self):
        t = self.com_corpo("Corpo.", "skills_sob_demanda:\n  - gama\n")
        self.assertEqual(self.erros(t), ["skill de terceiro sem cláusula 'Skill ausente'"])

    def test_citada_terceiro_sem_declarar(self):
        self.assertIn("skill citada sem declarar: gama", self.erros(self.com_corpo("Use `gama`.")))

    def test_sem_arquivo_dependencias(self):
        (self.raiz / "dependencias.json").unlink()
        self.assertEqual(self.erros(BASE), [])
        self.assertIn("skill inexistente: gama", self.erros(BASE.replace("  - alfa", "  - gama")))

    def test_skill_propria_e_dependencia(self):
        (self.raiz / "skills" / "gama").mkdir()
        (self.raiz / "skills" / "gama" / "SKILL.md").write_text("x", encoding="utf-8")
        t = BASE.replace("  - alfa", "  - gama") + "\n**Skill ausente:** pare.\n"
        self.assertEqual(self.erros(t), ["skill em skills/ e em dependencias.json: gama"])


if __name__ == "__main__":
    unittest.main()
