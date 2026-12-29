import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import esquema  # noqa: E402

NOMES = {
    "modok",
    "ant-man", "bishop", "black-widow", "colossus",
    "howard-the-duck", "iron-man", "jessica-jones", "legion",
    "living-tribunal", "mister-fantastic", "scarlet-witch", "she-hulk",
    "shuri", "taskmaster", "ultron", "war-machine",
    "watcher", "wong",
}
PREFIXO_PLUGIN = re.compile(r"\b[a-z]+-[a-z]+:[a-z-]+\b")
NIVEIS_RODADA2 = {
    "bishop": "forte", "howard-the-duck": "rapido", "shuri": "rapido", "she-hulk": "medio",
}


class TestAgentes(unittest.TestCase):
    def setUp(self):
        self.agentes = esquema.carregar_todos(RAIZ / "agentes")

    def test_19_agentes(self):
        nomes = [a.nome for a in self.agentes]
        self.assertEqual(len(nomes), 19)
        self.assertEqual(len(set(nomes)), 19)
        self.assertEqual(set(nomes), NOMES)

    def test_esquema_todos(self):
        erros = {a.nome: esquema.validar(a, RAIZ) for a in self.agentes}
        self.assertEqual({n: e for n, e in erros.items() if e}, {})

    def test_corpo_sem_prefixo_plugin(self):
        achados = {a.nome: PREFIXO_PLUGIN.findall(a.corpo) for a in self.agentes}
        self.assertEqual({n: f for n, f in achados.items() if f}, {})

    def test_niveis_rodada2(self):
        por_nome = {a.nome: a for a in self.agentes}
        for nome, valor in NIVEIS_RODADA2.items():
            with self.subTest(agente=nome):
                self.assertEqual(por_nome[nome].nivel, valor)

    def test_infra_verificador_regras(self):
        corpo = {a.nome: a for a in self.agentes}["iron-man"].corpo
        for frase in (
            "A instância verificadora recebe só a proposta e a evidência, nunca o raciocínio de quem pediu.",
            "A instância verificadora não despacha ninguém: revisa e devolve.",
        ):
            with self.subTest(frase=frase):
                self.assertIn(frase, corpo)


if __name__ == "__main__":
    unittest.main()
