import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
sys.path.insert(0, str(RAIZ))
import gerar  # noqa: E402
from adaptadores import claude  # noqa: E402
from tests.test_adaptador_claude import ag, arvore  # noqa: E402


def conteudo(pasta):
    return {p.relative_to(pasta).as_posix(): p.read_bytes() for p in Path(pasta).rglob("*") if p.is_file()}


class TestSincronizar(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        arvore(self.base, {"skills/plano/SKILL.md": "x", "skills/revisao/SKILL.md": "x", "skills/revisao/c.md": "x",
                           "guardas/guarda-segredo.mjs": "", "guardas/guarda-despacho.mjs": ""})
        self.antes = [ag("heroi-a", "nucleo", skills=["plano"]), ag("heroi-b", "dev", skills=["revisao"])]
        # revisao passa a ser usada por dois domínios: vai de stanlee-dev para stanlee-nucleo.
        self.depois = self.antes + [ag("heroi-c", "infra", skills=["revisao"])]

    def gerar(self, agentes, saida):
        gerar.sincronizar(lambda destino: claude.gerar(agentes, self.base / "skills", destino), saida)

    def test_skill_que_muda_de_plugin_sai_da_saida_antiga(self):
        saida, limpa = self.base / "dist", self.base / "limpa"
        self.gerar(self.antes, saida)
        self.assertTrue((saida / "stanlee-dev/skills/revisao/c.md").is_file())
        self.gerar(self.depois, saida)
        self.gerar(self.depois, limpa)
        self.assertFalse((saida / "stanlee-dev/skills").exists())
        self.assertTrue((saida / "stanlee-nucleo/skills/revisao/c.md").is_file())
        self.assertEqual(conteudo(saida), conteudo(limpa))

    def test_arquivo_removido_da_skill_sai_da_saida(self):
        saida, limpa = self.base / "dist", self.base / "limpa"
        self.gerar(self.antes, saida)
        (self.base / "skills/revisao/c.md").unlink()
        self.gerar(self.antes, saida)
        self.gerar(self.antes, limpa)
        self.assertEqual(conteudo(saida), conteudo(limpa))

    def test_nao_apaga_o_que_o_gerador_nao_criou(self):
        saida = self.base / "dist"
        arvore(saida, {"meu.txt": "a", "stanlee-dev/skills/minha/SKILL.md": "b",
                       "stanlee-dev/skills/revisao/nota.md": "c"})
        self.gerar(self.antes, saida)
        self.gerar(self.depois, saida)
        for r in ("meu.txt", "stanlee-dev/skills/minha/SKILL.md", "stanlee-dev/skills/revisao/nota.md"):
            self.assertTrue((saida / r).is_file(), r)
        self.assertFalse((saida / "stanlee-dev/skills/revisao/c.md").exists())

    def test_saida_sem_manifesto_so_sobrescreve(self):
        saida = self.base / "dist"
        arvore(saida, {"stanlee-dev/skills/revisao/SKILL.md": "antigo"})
        self.gerar(self.depois, saida)
        self.assertTrue((saida / "stanlee-dev/skills/revisao/SKILL.md").is_file())
        self.assertIn("stanlee-nucleo/skills/revisao/SKILL.md",
                      (saida / gerar.MANIFESTO).read_text(encoding="utf-8").splitlines())

    def test_manifesto_nao_sai_da_saida(self):
        saida = self.base / "dist"
        arvore(self.base, {"fora.txt": "x"})
        saida.mkdir()
        (saida / gerar.MANIFESTO).write_text("../fora.txt\n", encoding="utf-8")
        self.gerar(self.antes, saida)
        self.assertTrue((self.base / "fora.txt").is_file())


if __name__ == "__main__":
    unittest.main()
