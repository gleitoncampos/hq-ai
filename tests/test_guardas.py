import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

G = Path(__file__).resolve().parent.parent / "guardas"


def rodar(guarda, entrada, pasta=G):
    p = subprocess.run(["node", str(pasta / guarda)], input=json.dumps(entrada), capture_output=True, text=True)
    if p.returncode != 0:
        raise AssertionError(f"{guarda} saiu {p.returncode}: {p.stderr}")
    if not p.stdout.strip():
        return None
    return json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"]


class TestGuardas(unittest.TestCase):
    def test_despacho(self):
        for caso in json.loads((G / "casos-despacho.json").read_text()):
            alvo, esperado = caso[0], caso[1]
            entrada = {"tool_name": "Agent", "tool_input": {"description": "x", "prompt": "y"}}
            if alvo is not None:
                entrada["tool_input"]["subagent_type"] = alvo
            if len(caso) > 2:
                entrada["agent_type"] = caso[2]
            with self.subTest(caso=caso):
                self.assertEqual(rodar("guarda-despacho.mjs", entrada), esperado)

    def test_segredo(self):
        for ferramenta, entrada, esperado in json.loads((G / "casos-segredo.json").read_text()):
            with self.subTest(ferramenta=ferramenta, entrada=entrada):
                self.assertEqual(rodar("guarda-segredo.mjs", {"tool_name": ferramenta, "tool_input": entrada}), esperado)

    def test_entrada_invalida(self):
        for guarda in ("guarda-despacho.mjs", "guarda-segredo.mjs"):
            p = subprocess.run(["node", str(G / guarda)], input="não é json", capture_output=True, text=True)
            self.assertEqual((p.returncode, p.stdout), (0, ""))


class TestGuardaTopologia(unittest.TestCase):
    TOPOLOGIA = {"storm": ["cyclops", "Explore"], "gambit": [],
                 "iron-man": ["jack-kirby"], "stan-lee": ["jack-kirby"]}
    PRODUTO = "stanlee-produto:storm"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        shutil.copy(G / "guarda-despacho.mjs", self.d)
        (self.d / "topologia.json").write_text(json.dumps(self.TOPOLOGIA), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def decidir(self, alvo, quem=None):
        entrada = {"tool_name": "Agent", "tool_input": {"subagent_type": alvo}}
        if quem:
            entrada["agent_type"] = quem
        return rodar("guarda-despacho.mjs", entrada, self.d)

    def test_alvo_fora_da_topologia_nega(self):
        for alvo in ("stanlee-infra:war-machine", "general-purpose"):
            self.assertEqual(self.decidir(alvo, self.PRODUTO), "deny", alvo)
        self.assertEqual(self.decidir("Explore", "stanlee-produto:gambit"), "deny")

    def test_mensagem_lista_alvos(self):
        entrada = {"tool_name": "Agent", "agent_type": self.PRODUTO, "tool_input": {"subagent_type": "Plan"}}
        p = subprocess.run(["node", str(self.d / "guarda-despacho.mjs")], input=json.dumps(entrada),
                           capture_output=True, text=True)
        self.assertEqual(json.loads(p.stdout)["hookSpecificOutput"]["permissionDecisionReason"],
                         "Guarda stanlee: storm não despacha Plan. "
                         "Alvos permitidos: cyclops, Explore.")

    def test_alvo_na_topologia_passa(self):
        for alvo in ("stanlee-produto:cyclops", "Explore"):
            self.assertIsNone(self.decidir(alvo, self.PRODUTO), alvo)

    def test_alvo_de_outro_plugin_nega(self):
        self.assertEqual(self.decidir("outro:cyclops", self.PRODUTO), "deny")
        for alvo in (" Stanlee-Produto:cyclops ", "stanlee-produto:cyclops"):
            self.assertIsNone(self.decidir(alvo, self.PRODUTO), alvo)
        entrada = {"tool_name": "Agent", "agent_type": self.PRODUTO,
                   "tool_input": {"subagent_type": "outro:cyclops"}}
        p = subprocess.run(["node", str(self.d / "guarda-despacho.mjs")], input=json.dumps(entrada),
                           capture_output=True, text=True)
        self.assertEqual(json.loads(p.stdout)["hookSpecificOutput"]["permissionDecisionReason"],
                         "Guarda stanlee: storm não despacha outro:cyclops. "
                         "Alvos permitidos: cyclops, Explore.")

    def test_sem_agent_type_ou_fora_do_mapa_passa(self):
        for quem in (None, "general-purpose", "constructor", "outro:storm"):
            self.assertIsNone(self.decidir("stanlee-infra:war-machine", quem), quem)

    def test_sem_subagent_type_vale_general_purpose(self):
        for tool_input in ({"prompt": "x"}, {"prompt": "x", "subagent_type": ""}):
            com_mapa = {"tool_name": "Agent", "agent_type": self.PRODUTO, "tool_input": tool_input}
            self.assertEqual(rodar("guarda-despacho.mjs", com_mapa, self.d), "deny", tool_input)
            for fora in ({}, {"agent_type": "general-purpose"}):
                entrada = {"tool_name": "Agent", "tool_input": tool_input, **fora}
                self.assertIsNone(rodar("guarda-despacho.mjs", entrada, self.d), entrada)

    def test_exclusivos_antes_da_topologia(self):
        # na topologia, mas exclusivo: continua negado; o único autorizado continua passando
        self.assertEqual(self.decidir("jack-kirby", "stanlee-infra:iron-man"), "deny")
        self.assertIsNone(self.decidir("jack-kirby", "stanlee-manutencao:stan-lee"))
        self.assertEqual(self.decidir("stan-lee"), "deny")

    def test_topologia_ilegivel_nao_bloqueia(self):
        (self.d / "topologia.json").write_text("não é json", encoding="utf-8")
        self.assertIsNone(self.decidir("general-purpose", self.PRODUTO))


if __name__ == "__main__":
    unittest.main()
