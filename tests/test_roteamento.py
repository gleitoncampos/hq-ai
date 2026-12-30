import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import esquema  # noqa: E402
import roteamento  # noqa: E402

SCRIPT = RAIZ / "scripts" / "roteamento.py"

MODELO = """---
nome: {nome}
dominio: qualidade
papel: {papel}
descricao: "x. NÃO use para y."
skills: []
capacidades:
  - despacho
despacha:
{despacha}
nivel: medio
---
corpo
"""


def montar(agentes):
    d = Path(tempfile.mkdtemp()) / "agentes" / "qualidade"
    d.mkdir(parents=True)
    for nome, papel, alvos in agentes:
        desp = "\n".join(f"  - {a}" for a in alvos) if alvos else "  []"
        texto = MODELO.format(nome=nome, papel=papel, despacha=desp)
        if not alvos:
            texto = texto.replace("despacha:\n  []", "despacha: []")
        (d / f"{nome}.md").write_text(texto, encoding="utf-8")
    return esquema.carregar_todos(d.parent)


class TestRoteamento(unittest.TestCase):
    def test_alvo_inexistente(self):
        ag = montar([("heroi-a", "chefe", ["heroi-fantasma"])])
        self.assertTrue(any("heroi-fantasma" in e for e in roteamento.verificar(ag)))

    def test_alvo_nativo_ok(self):
        ag = montar([("heroi-a", "chefe", ["general-purpose"])])
        self.assertEqual(roteamento.verificar(ag), [])

    def test_apoio_despacha_sem_aresta(self):
        ag = montar([("heroi-a", "apoio", ["heroi-b"]), ("heroi-b", "apoio", [])])
        self.assertTrue(any("apoio" in e for e in roteamento.verificar(ag)))
        self.assertEqual(roteamento.verificar(ag, {("heroi-a", "heroi-b")}), [])

    def test_instancia_de_si_exige_aresta(self):
        ag = montar([("heroi-a", "apoio", ["heroi-a"])])
        self.assertIn("heroi-a: apoio despacha heroi-a sem aresta na origem", roteamento.verificar(ag))
        self.assertEqual(roteamento.verificar(ag, {("heroi-a", "heroi-a")}), [])

    def test_topologia_igual_origem(self):
        frente = os.environ.get("STANLEE_FRENTE")
        if not frente:
            self.skipTest("STANLEE_FRENTE ausente")
        inv = json.loads((Path(frente) / "inventario.json").read_text(encoding="utf-8"))
        esperado = {(a["nome_novo"], d) for a in inv for d in a["despacha_novo"]}
        self.assertEqual(roteamento.arestas(esquema.carregar_todos(RAIZ / "agentes")), esperado)

    def test_apoio_despachos_cobre_repo(self):
        ag = esquema.carregar_todos(RAIZ / "agentes")
        self.assertEqual(roteamento.verificar(ag, roteamento.carregar_apoio(RAIZ / "apoio-despachos.json")), [])

    def test_apoio_despachos_igual_origem(self):
        frente = os.environ.get("STANLEE_FRENTE")
        if not frente:
            self.skipTest("STANLEE_FRENTE ausente")
        inv = json.loads((Path(frente) / "inventario.json").read_text(encoding="utf-8"))
        ag = {a.nome: a for a in esquema.carregar_todos(RAIZ / "agentes")}
        origem = {(a["nome_novo"], d) for a in inv for d in a["despacha_novo"]
                  if ag[a["nome_novo"]].papel != "chefe"}
        self.assertEqual(roteamento.carregar_apoio(RAIZ / "apoio-despachos.json"), origem)

    def test_esperado_nao_absorve_apoio(self):
        agentes = montar([("heroi-a", "apoio", ["heroi-b"]), ("heroi-b", "apoio", [])])
        raiz = agentes[0].caminho.parents[2]
        (raiz / "apoio-despachos.json").write_text(json.dumps([["heroi-a", "heroi-b"]]), encoding="utf-8")
        inv = raiz / "inventario.json"
        inv.write_text(json.dumps([{"nome_novo": n, "despacha_novo": []} for n in ("heroi-a", "heroi-b")]),
                       encoding="utf-8")
        p = subprocess.run([sys.executable, str(SCRIPT), str(raiz / "agentes"), "--esperado", str(inv)],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        self.assertIn("aresta nova: heroi-a -> heroi-b", p.stdout)
        self.assertNotIn("sem aresta na origem", p.stdout)

    def test_carregar_apoio_ausente(self):
        self.assertEqual(roteamento.carregar_apoio(Path(tempfile.mkdtemp()) / "nada.json"), set())

    def test_pasta_inexistente_nao_regrava(self):
        tmp = Path(tempfile.mkdtemp())
        p = subprocess.run([sys.executable, str(SCRIPT), str(tmp / "--help")], capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertFalse((tmp / "ROTEAMENTO.md").exists())

    def test_pasta_vazia_nao_regrava(self):
        tmp = Path(tempfile.mkdtemp())
        (tmp / "agentes").mkdir()
        p = subprocess.run([sys.executable, str(SCRIPT), str(tmp / "agentes")], capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertFalse((tmp / "ROTEAMENTO.md").exists())


if __name__ == "__main__":
    unittest.main()
