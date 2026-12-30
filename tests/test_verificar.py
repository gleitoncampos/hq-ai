import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "verificar.py"
EMAIL = "1+fulano@users.noreply.github.com"


def rodar(raiz, termos, *extra):
    arq = Path(raiz).parent / "termos.txt"
    arq.write_text("\n".join(["# comentario", *termos]) + "\n", encoding="utf-8")
    p = subprocess.run(
        [sys.executable, str(SCRIPT), "--termos", str(arq), *extra, str(raiz)],
        capture_output=True, text=True,
    )
    return p.returncode, p.stdout


class TestVerificar(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name) / "repo"
        self.raiz.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def test_conteudo_com_termo(self):
        (self.raiz / "a.md").write_text("projeto da Acme\n", encoding="utf-8")
        rc, out = rodar(self.raiz, ["acme"])
        self.assertEqual(rc, 1)
        self.assertIn(":1: acme", out)

    def test_caminho_com_termo(self):
        (self.raiz / "docs").mkdir()
        (self.raiz / "docs" / "acme-guia.md").write_text("limpo\n", encoding="utf-8")
        rc, out = rodar(self.raiz, ["acme"])
        self.assertEqual(rc, 1)
        self.assertIn("acme-guia.md", out)

    def test_sensivel_maiuscula(self):
        (self.raiz / "a.md").write_text("zorg minusculo\n", encoding="utf-8")
        rc, _ = rodar(self.raiz, [r"(?-i:\bZorg\b)"])
        self.assertEqual(rc, 0)
        (self.raiz / "a.md").write_text("Zorg maiusculo\n", encoding="utf-8")
        rc, _ = rodar(self.raiz, [r"(?-i:\bZorg\b)"])
        self.assertEqual(rc, 1)

    def test_historico_git(self):
        (self.raiz / "a.md").write_text("limpo\n", encoding="utf-8")
        g = ["git", "-C", str(self.raiz)]
        subprocess.run([*g, "init", "-q"], check=True)
        subprocess.run([*g, "add", "-A"], check=True)
        subprocess.run([*g, "-c", "user.name=fulano", "-c", "user.email=fulano@acme.test",
                        "commit", "-qm", "inicial"], check=True)
        rc, _ = rodar(self.raiz, ["acme"])
        self.assertEqual(rc, 0)
        rc, out = rodar(self.raiz, ["acme"], "--historico")
        self.assertEqual(rc, 1)
        self.assertIn("historico", out)

    def test_ignora_git_e_dist(self):
        (self.raiz / "dist").mkdir()
        (self.raiz / "dist" / "x.md").write_text("acme\n", encoding="utf-8")
        rc, _ = rodar(self.raiz, ["acme"])
        self.assertEqual(rc, 0)

    def test_dist_aninhado_nao_e_ignorado(self):
        (self.raiz / "src" / "dist").mkdir(parents=True)
        (self.raiz / "src" / "dist" / "x.md").write_text("acme\n", encoding="utf-8")
        rc, _ = rodar(self.raiz, ["acme"])
        self.assertEqual(rc, 1)

    def test_limpo(self):
        (self.raiz / "a.md").write_text("nada aqui\n", encoding="utf-8")
        rc, out = rodar(self.raiz, ["acme"])
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip().splitlines()[-1], "0 ocorrências")

    def commitar(self, nome="fulano", email=EMAIL, msg="inicial", texto="limpo\n"):
        (self.raiz / "a.md").write_text(texto, encoding="utf-8")
        g = ["git", "-C", str(self.raiz)]
        subprocess.run([*g, "init", "-q"], check=True)
        subprocess.run([*g, "add", "-A"], check=True)
        subprocess.run([*g, "-c", f"user.name={nome}", "-c", f"user.email={email}",
                        "commit", "-qm", msg], check=True)

    def rodar_permitindo(self):
        return rodar(self.raiz, ["fulano"], "--historico", "--permitir-autor", EMAIL)

    def test_permitir_autor_libera_identidade(self):
        self.commitar()
        self.assertEqual(rodar(self.raiz, ["fulano"], "--historico")[0], 1)
        self.assertEqual(self.rodar_permitindo()[0], 0)

    def test_permitir_autor_nao_libera_arquivo(self):
        self.commitar(texto="fulano\n")
        self.assertEqual(self.rodar_permitindo()[0], 1)

    def test_permitir_autor_nao_libera_mensagem(self):
        self.commitar(msg="ajuste do fulano")
        self.assertEqual(self.rodar_permitindo()[0], 1)

    def test_permitir_autor_outro_email(self):
        self.commitar(email="fulano@exemplo.test")
        self.assertEqual(self.rodar_permitindo()[0], 1)

    def test_permitir_autor_outro_nome(self):
        self.commitar(nome="Fulano da Silva")
        self.assertEqual(self.rodar_permitindo()[0], 1)


DEPS = """{
  "caveman": {
    "repo": "fulano/caveman",
    "caminho": "."
  },
  "deep-research-pro": {
    "repo": "fulano/deep-research-pro",
    "caminho": "."
  },
  "adversarial-analysis-pro": {
    "repo": "fulano/adversarial-analysis-pro",
    "caminho": "."
  }
}
"""
README = """| skill | repo | licença | flags extras |
|---|---|---|---|
| `deep-research-pro` | fulano/deep-research-pro | MIT | — |
| `adversarial-analysis-pro` | fulano/adversarial-analysis-pro | MIT | — |
"""


class TestEnderecoDasSkills(unittest.TestCase):
    """O termo só passa no endereço das skills deep-research-pro e adversarial-analysis-pro."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name) / "repo"
        self.raiz.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def escrever(self, deps=DEPS.replace("fulano/caveman", "outro/caveman"), readme=README, **extra):
        (self.raiz / "dependencias.json").write_text(deps, encoding="utf-8")
        (self.raiz / "README.md").write_text(readme, encoding="utf-8")
        for nome, texto in extra.items():
            (self.raiz / f"{nome}.md").write_text(texto, encoding="utf-8")

    def commitar(self):
        g = ["git", "-C", str(self.raiz)]
        subprocess.run([*g, "init", "-q"], check=True)
        subprocess.run([*g, "add", "-A"], check=True)
        subprocess.run([*g, "-c", "user.name=x", "-c", "user.email=x@y.test", "commit", "-qm", "inicial"], check=True)

    def test_endereco_liberado(self):
        self.escrever()
        self.assertEqual(rodar(self.raiz, ["fulano"]), (0, "0 ocorrências\n"))

    def test_endereco_de_outra_skill_barrado(self):
        self.escrever(deps=DEPS)
        rc, out = rodar(self.raiz, ["fulano"])
        self.assertEqual(rc, 1)
        self.assertIn("dependencias.json:3: fulano", out)

    def test_outro_campo_de_dependencias_barrado(self):
        self.escrever(deps=DEPS.replace('"caminho": "."', '"caminho": "fulano"', 1))
        self.assertEqual(rodar(self.raiz, ["fulano"])[0], 1)

    def test_endereco_fora_da_celula_barrado(self):
        for readme in (README.replace("| MIT | — |", "| fulano | — |", 1),
                       README + "veja fulano/deep-research-pro\n",
                       README.replace("| `deep-research-pro` |", "| `deep-research-pro` | x |", 1)):
            with self.subTest(readme=readme):
                self.escrever(readme=readme)
                self.assertEqual(rodar(self.raiz, ["fulano"])[0], 1)

    def test_endereco_em_outro_arquivo_barrado(self):
        self.escrever(outro="fulano/deep-research-pro\n")
        rc, out = rodar(self.raiz, ["fulano"])
        self.assertEqual(rc, 1)
        self.assertIn("outro.md:1: fulano", out)

    def test_historico_liberado_so_no_endereco(self):
        self.escrever()
        self.commitar()
        self.assertEqual(rodar(self.raiz, ["fulano"], "--historico")[0], 0)
        self.escrever(outro="fulano/deep-research-pro\n")
        self.commitar()
        (self.raiz / "outro.md").unlink()
        rc, out = rodar(self.raiz, ["fulano"], "--historico")
        self.assertEqual(rc, 1)
        self.assertIn("historico-diff", out)

    def test_historico_mensagem_barrada(self):
        self.escrever()
        g = ["git", "-C", str(self.raiz)]
        subprocess.run([*g, "init", "-q"], check=True)
        subprocess.run([*g, "add", "-A"], check=True)
        subprocess.run([*g, "-c", "user.name=x", "-c", "user.email=x@y.test", "commit", "-qm",
                        "fulano/deep-research-pro"], check=True)
        self.assertEqual(rodar(self.raiz, ["fulano"], "--historico")[0], 1)


if __name__ == "__main__":
    unittest.main()
