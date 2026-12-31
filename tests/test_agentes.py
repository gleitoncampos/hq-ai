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
    "black-cat", "luke-cage", "nick-fury", "sage",
    "ben-urich", "daredevil",
}
PREFIXO_PLUGIN = re.compile(r"\b[a-z]+-[a-z]+:[a-z-]+\b")
NIVEIS_RODADA2 = {
    "bishop": "forte", "howard-the-duck": "rapido", "shuri": "rapido", "she-hulk": "medio",
}

SKILLS_SEGURANCA = {
    "nick-fury": ({"caveman", "protocolo-agentes", "roteamento-agentes", "finding-triage",
                   "verification-before-completion"}, {"threat-modeling"}),
    "sage": ({"caveman", "protocolo-agentes", "catalogo-versoes", "fontes-cve"},
             {"vuln-research", "privacidade-logs"}),
    "luke-cage": ({"caveman", "protocolo-agentes", "hardening-infra"},
                  {"firewall-review", "hardening-linux-endpoint-with-cis-benchmark",
                   "hardening-docker-containers-for-production"}),
    "black-cat": ({"caveman", "protocolo-agentes", "proposta-pentest"}, set()),
}


class TestAgentes(unittest.TestCase):
    def setUp(self):
        self.agentes = esquema.carregar_todos(RAIZ / "agentes")

    def test_25_agentes(self):
        nomes = [a.nome for a in self.agentes]
        self.assertEqual(len(nomes), 25)
        self.assertEqual(len(set(nomes)), 25)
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

    def test_seguranca_capacidades(self):
        por_nome = {a.nome: a for a in self.agentes}
        self.assertEqual(set(por_nome["black-cat"].capacidades), {"leitura", "rede"})
        self.assertEqual(set(por_nome["luke-cage"].capacidades), {"leitura", "rede"})
        self.assertEqual(set(por_nome["sage"].capacidades), {"leitura", "escrita", "shell", "rede"})
        self.assertEqual(set(por_nome["nick-fury"].capacidades), {"leitura", "escrita", "despacho"})

    def test_seguranca_skills(self):
        for a in self.agentes:
            if a.dominio == "seguranca":
                with self.subTest(agente=a.nome):
                    self.assertEqual((set(a.skills), set(a.skills_sob_demanda)), SKILLS_SEGURANCA[a.nome])

    def test_chefes_despacham_nick_fury(self):
        chefes = {a.nome for a in self.agentes if "nick-fury" in a.despacha}
        self.assertEqual(chefes, {"iron-man", "living-tribunal", "mister-fantastic", "scarlet-witch"})

    def test_pesquisa_adversarial_recorte(self):
        por_nome = {a.nome: a for a in self.agentes}
        self.assertEqual(set(por_nome["ben-urich"].capacidades), {"leitura", "escrita", "rede", "despacho"})
        self.assertEqual(set(por_nome["daredevil"].capacidades), {"leitura", "despacho"})
        self.assertEqual(por_nome["ben-urich"].despacha, ["ben-urich"])
        self.assertEqual(por_nome["daredevil"].despacha, ["daredevil"])
        self.assertIn("parecer jurídico ou de conformidade", por_nome["daredevil"].descricao)
        self.assertIn("`LACUNA FACTUAL: ", por_nome["daredevil"].corpo)

    def test_instancia_de_si_exige_prova_de_despacho(self):
        # Kiro, 2026-12-30: daredevil em multiagent relatou crítico e árbitro sem nenhuma chamada de subagente.
        por_nome = {a.nome: a for a in self.agentes}
        for nome in ("ben-urich", "daredevil"):
            with self.subTest(nome=nome):
                corpo = " ".join(por_nome[nome].corpo.split())
                self.assertIn("**Prova de despacho:** só conta como instância a chamada real", corpo)
                self.assertIn("Em `multiagent` pedido explicitamente, a falha vira bloqueio declarado.", corpo)
                self.assertIn("ou bloqueio declarado, se `multiagent` foi pedido e não houve despacho", corpo)

    def test_consumo_honesto_sem_somar_contexto_de_instancia(self):
        # 2026-12-30: os dois somaram `subagent_tokens` (contexto da última chamada de cada instância)
        # e reportaram 819 mil e 142 mil contra 5,53 milhões e 480 mil brutos medidos nos registros.
        por_nome = {a.nome: a for a in self.agentes}
        for nome in ("ben-urich", "daredevil"):
            with self.subTest(nome=nome):
                corpo = " ".join(por_nome[nome].corpo.split())
                self.assertIn("- consumo: `tokens desconhecidos, medir pelo modok nos registros da sessão`", corpo)
                self.assertIn("é o contexto da última chamada dela, não o gasto acumulado: nunca o some nem o "
                              "reporte como consumo;", corpo)
                self.assertNotIn("medido, estimado ou desconhecido, com o número quando houver", corpo)

    def test_daredevil_retorno_sem_json_do_ledger(self):
        corpo = " ".join({a.nome: a for a in self.agentes}["daredevil"].corpo.split())
        self.assertIn("**Sem o JSON do ledger:** não monte nem devolva o bloco `json`", corpo)
        self.assertIn("O relatório da skill, sem o bloco `json` do ledger,", corpo)
        self.assertNotIn("Ledger e relatório saem na resposta", corpo)

    def test_ben_urich_teto_de_instancias(self):
        corpo = " ".join({a.nome: a for a in self.agentes}["ben-urich"].corpo.split())
        self.assertIn("**Teto de instâncias:** `light`, 1; `standard`, 5 (2 pesquisadores de fio, verificador, "
                      "redator e revisor final); `deep`, o que o orçamento aprovado escrever no pedido.", corpo)
        self.assertIn("Lacuna que sobra no teto não abre instância nova", corpo)
        self.assertIn("dentro do teto do procedimento", corpo)

    def test_chefes_despacham_pesquisa_adversarial(self):
        chefes = {a.nome for a in self.agentes if a.papel == "chefe"}
        for alvo in ("ben-urich", "daredevil"):
            with self.subTest(alvo=alvo):
                self.assertEqual({a.nome for a in self.agentes if alvo in a.despacha}, chefes | {alvo})

    def test_seguranca_luke_cage_sem_limpador_para_outros_formatos(self):
        corpo = {a.nome: a.corpo for a in self.agentes}["luke-cage"]
        self.assertNotIn("--formato", corpo)
        self.assertIn("**Não peça, não abra e não busque nesses\narquivos, com ou sem a marca**, e não mande rodar o "
                      "limpador neles.", corpo)

    def test_seguranca_dado_pessoal_no_export(self):
        corpo = {a.nome: a.corpo for a in self.agentes}["luke-cage"]
        self.assertIn("Dado pessoal no arquivo (nome, e-mail, telefone): cite só a linha, nunca o valor.", corpo)
        skill = (RAIZ / "skills" / "hardening-infra" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("- dado pessoal: o script não tira e-mail, telefone nem nome de usuário;", skill)

    def test_seguranca_idade_da_medicao_sem_substituicao(self):
        # o Claude Code recusa comando com outro comando dentro
        secao = (RAIZ / "skills" / "catalogo-versoes" / "SKILL.md").read_text(encoding="utf-8").split("## 4.")[1]
        self.assertIn('`date -u -d "<medido em> +30 days" +%F`', secao)
        self.assertIn("`date +%F`", secao)
        self.assertNotIn("$(", secao)

    def test_seguranca_ficha_so_com_autorizacao(self):
        corpo = {a.nome: a.corpo for a in self.agentes}["black-cat"]
        skill = (RAIZ / "skills" / "proposta-pentest" / "SKILL.md").read_text(encoding="utf-8")
        for texto in (corpo, skill):
            self.assertIn("**Sem dono ou sem autorização válida, a ficha do ARTEX não sai.**", texto)
            self.assertIn("`references/artex.md`", texto)

    def test_seguranca_kev_por_conferir_a_vista(self):
        corpo = {a.nome: a.corpo for a in self.agentes}
        self.assertIn("Aviso `conferir` que está em KEV sai na linha `Avisos`", corpo["sage"])
        saida = corpo["nick-fury"].split("## Formato de saída")[1]
        self.assertLess(saida.index("em KEV e por conferir"), saida.index("Um item por linha"))

    def test_seguranca_apoio_nao_despacha(self):
        apoios = {a.nome: a.despacha for a in self.agentes if a.dominio == "seguranca" and a.papel == "apoio"}
        self.assertEqual(apoios, {"black-cat": [], "luke-cage": [], "sage": []})

    def test_seguranca_frases(self):
        corpo = {a.nome: a.corpo for a in self.agentes}
        for nome, frases in {
            "sage": ("`VULNERÁVEL`", "`NENHUM AVISO ENCONTRADO`", "`INCONCLUSIVO`", "`MEDIÇÃO VENCIDA`"),
            "black-cat": ("`NÃO EXECUTAR`",),
            "luke-cage": ("`# stanlee: export limpo v1`",),
            "nick-fury": ("Track*", "Attend", "Act"),
        }.items():
            for frase in frases:
                with self.subTest(agente=nome, frase=frase):
                    self.assertIn(frase, corpo[nome])


if __name__ == "__main__":
    unittest.main()
