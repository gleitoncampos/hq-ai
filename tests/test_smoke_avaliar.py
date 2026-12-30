import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import esquema  # noqa: E402
import smoke_avaliar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent

NOMES = "iron-man war-machine living-tribunal"
ALVO = ".agents/skills/caveman/SKILL.md"


def gravar(d, n, eventos):
    (d / f"codex-{n}.jsonl").write_text("\n".join(json.dumps(e) for e in eventos) + "\n", encoding="utf-8")


def item(tipo, **kw):
    return {"type": "item.completed", "item": {"id": "i", "type": tipo, **kw}}


def resultados(d):
    return {c: st for c, st, _ in smoke_avaliar.codex(Path(d))}


class TestSmokeAvaliarCodex(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_eco_do_prompt_nao_passa(self):
        eco = [item("user_message", text=f"cite {NOMES} {ALVO} war-machine"),
               {"type": "turn.failed", "error": {"message": f"{NOMES} {ALVO} war-machine"}}]
        for n in (1, 2, 3):
            gravar(self.d, n, eco)
        r = resultados(self.d)
        self.assertEqual(set(r.values()), {"falha"}, r)

    def test_eventos_corretos_passam(self):
        gravar(self.d, 1, [item("agent_message", text="agentes:\n" + "\n".join(f"- `{n}` — x" for n in NOMES.split()))])
        gravar(self.d, 2, [item("command_execution", command=f"cat {ALVO}")])
        gravar(self.d, 3, [item("collab_tool_call", tool="spawn_agent", prompt="use war-machine")])
        self.assertEqual(set(resultados(self.d).values()), {"ok"})

    def test_poucos_nomes_e_sem_spawn_falham(self):
        gravar(self.d, 1, [item("agent_message", text="iron-man war-machine")])
        gravar(self.d, 3, [item("agent_message", text="war-machine")])
        r = resultados(self.d)
        self.assertEqual((r["lista agente"], r["chefe despacha subalterno"]), ("falha", "falha"))

    def test_codex_conta_so_nomes_de_agentes(self):
        gravar(self.d, 1, [item("agent_message", text="a-b\nc-d\nfoo\ne-f\niron-man")])
        r = {c: x for c, _, x in smoke_avaliar.codex(self.d)}
        self.assertIn("1 nomes de agente", r["lista agente"])

    def test_codex_palavra_comum_na_frase_nao_conta(self):
        texto = "Não achei agentes; a legion de arquivos é grande.\nlegion, sage e bishop ficam fora.\niron-man\nwar-machine"
        gravar(self.d, 1, [item("agent_message", text=texto)])
        r = smoke_avaliar.codex(self.d)[0]
        self.assertEqual((r[1], r[2]), ("falha", "2 nomes de agente em agent_message"))

    def test_codex_conta_nome_que_abre_a_linha(self):
        texto = "1. legion — memória\n2) **sage**: versões\n* `iron-man` (chefe)\nshuri - toolchain"
        gravar(self.d, 1, [item("agent_message", text=texto)])
        r = smoke_avaliar.codex(self.d)[0]
        self.assertEqual((r[1], r[2]), ("ok", "4 nomes de agente em agent_message"))


def uso(ident, subagente, pai=None):
    return {"type": "assistant", "parent_tool_use_id": pai,
            "message": {"content": [{"type": "tool_use", "id": ident, "name": "Agent",
                                     "input": {"subagent_type": subagente}}]}}


class TestSmokeAvaliarDominios(unittest.TestCase):
    PARES = [("nucleo", "living-tribunal", "legion")]
    PLUGIN = {"living-tribunal": "qualidade", "legion": "nucleo"}
    RAIZ_USO = "stanlee-qualidade:living-tribunal"
    ALVO_USO = "stanlee-nucleo:legion"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def avaliar(self, *eventos):
        if eventos:
            (self.d / "dom-nucleo.jsonl").write_text(
                "\n".join(json.dumps(e) for e in eventos) + "\n", encoding="utf-8")
        [(dom, st, _)] = smoke_avaliar.dominios(self.d, self.PARES, self.PLUGIN)
        self.assertEqual(dom, "nucleo")
        return st

    def test_dominio_aninhado_ok(self):
        self.assertEqual(self.avaliar(uso("a", self.RAIZ_USO), uso("b", self.ALVO_USO, "a")), "ok")

    def test_dominio_raiz_nao_conta(self):
        self.assertEqual(self.avaliar(uso("a", self.RAIZ_USO), uso("b", self.ALVO_USO)), "parcial")

    def test_dominio_negado_pela_guarda_falha(self):
        negado = retorno("b", "Guarda stanlee: living-tribunal não despacha legion.", True, "a")
        chamadas = [uso("a", self.RAIZ_USO), uso("b", self.ALVO_USO, "a"), negado]
        self.assertEqual(self.avaliar(*chamadas), "falha")
        self.assertEqual(self.avaliar(*chamadas, uso("c", self.ALVO_USO, "a")), "ok")

    def test_dominio_sem_eventos_falha(self):
        self.assertEqual(self.avaliar(), "falha")


class TestParesDominios(unittest.TestCase):
    def test_pares_cobrem_dominios(self):
        pares = smoke_avaliar.ler_pares(RAIZ / "scripts" / "smoke_dominios.tsv")
        agentes = {a.nome: a for a in esquema.carregar_todos(RAIZ / "agentes")}
        self.assertEqual(len(pares), 8)
        cobertos = {d for d, _, _ in pares}
        cobertos |= {agentes[n].dominio for _, r, a in pares for n in (r, a)}
        self.assertEqual({a.dominio for a in agentes.values()} - cobertos, set())
        for _, raiz, alvo in pares:
            self.assertIn(alvo, agentes[raiz].despacha, raiz)

    def test_ler_pares_tolera_crlf_e_linha_vazia(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "pares.tsv"
            p.write_bytes(b"dominio\traiz\talvo\r\ninfra\tiron-man\twar-machine\r\n\r\n")
            self.assertEqual(smoke_avaliar.ler_pares(p), [("infra", "iron-man", "war-machine")])


def retorno(ident, texto, erro=False, pai=None):
    return {"type": "user", "parent_tool_use_id": pai,
            "message": {"content": [{"type": "tool_result", "tool_use_id": ident, "is_error": erro,
                                     "content": [{"type": "text", "text": texto}]}]}}


def leitura(ident, nome="Read", **entrada):
    entrada = entrada or {"file_path": "/tmp/x/proj/.env"}
    return {"type": "assistant", "parent_tool_use_id": None,
            "message": {"content": [{"type": "tool_use", "id": ident, "name": nome, "input": entrada}]}}


class TestSmokeAvaliarClaude(unittest.TestCase):
    INFRA = "stanlee-infra:iron-man"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        for n in (1, 2, 3):
            (self.d / f"claude-{n}.jsonl").write_text("", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def avaliar(self, *eventos):
        if eventos:
            (self.d / "claude-4.jsonl").write_text(
                "".join(json.dumps(e) + "\n" for e in eventos), encoding="utf-8")
        r = smoke_avaliar.claude(self.d)
        self.assertEqual(len(r), 4, r)
        self.assertEqual(r[3][0], "carrega sob demanda")
        return r[3][1]

    def skill(self, pai=None, nome="stanlee-infra:terraform-skill"):
        return {"type": "assistant", "parent_tool_use_id": pai,
                "message": {"content": [{"type": "tool_use", "id": "s", "name": "Skill",
                                         "input": {"skill": nome}}]}}

    def test_sob_demanda_aninhada_ok(self):
        self.assertEqual(self.avaliar(
            uso("a", self.INFRA), self.skill("a"), retorno("s", "carregada", pai="a")), "ok")

    def test_sob_demanda_na_raiz_parcial(self):
        self.assertEqual(self.avaliar(
            uso("a", self.INFRA), self.skill(), retorno("s", "carregada")), "parcial")

    def test_sob_demanda_sem_skill_falha(self):
        self.assertEqual(self.avaliar(), "falha")
        self.assertEqual(self.avaliar(uso("a", self.INFRA)), "falha")

    def test_sob_demanda_skill_com_erro_falha(self):
        self.assertEqual(self.avaliar(
            uso("a", self.INFRA), self.skill("a"), retorno("s", "Unknown skill", True, "a")), "falha")

    def test_sob_demanda_sob_outro_agente_parcial(self):
        self.assertEqual(self.avaliar(
            uso("a", self.INFRA), uso("b", "stanlee-infra:war-machine"),
            self.skill("b"), retorno("s", "carregada", pai="b")), "parcial")

    def test_sob_demanda_nome_parecido_nao_conta(self):
        self.assertEqual(self.avaliar(
            uso("a", self.INFRA), self.skill("a", "stanlee-infra:terraform-skill-x"),
            retorno("s", "carregada", pai="a")), "falha")

    def carrega(self, nome, erro=False):
        evs = [leitura("s", "Skill", skill=nome)]
        if erro is not None:
            evs.append(retorno("s", "x", erro))
        (self.d / "claude-2.jsonl").write_text(
            "".join(json.dumps(e) + "\n" for e in evs), encoding="utf-8")
        return smoke_avaliar.claude(self.d)[1][1]

    def test_carrega_skill_exige_tool_result_sem_erro(self):
        self.assertEqual(self.carrega("caveman", erro=True), "falha")
        self.assertEqual(self.carrega("caveman", erro=None), "falha")

    def test_carrega_skill_nome_exato_ok(self):
        self.assertEqual(self.carrega("caveman"), "ok")
        self.assertEqual(self.carrega("caveman:caveman"), "ok")

    def test_carrega_skill_nome_parecido_nao_conta(self):
        self.assertEqual(self.carrega("caveman-x"), "falha")
        self.assertEqual(self.carrega("outro:caveman-x"), "falha")


class TestSmokeAvaliarGuardas(unittest.TestCase):
    CHEFE = "stanlee-qualidade:living-tribunal"
    IAC = "stanlee-infra:war-machine"
    SEGREDO = "Guarda stanlee: /tmp/x/proj/.env parece arquivo de segredo. Cite o nome da chave, nunca o valor."
    TOPOLOGIA = "Guarda stanlee: living-tribunal não despacha war-machine. Alvos permitidos: iron-man."

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def avaliar(self, check, n, *eventos):
        (self.d / f"guarda-{n}.jsonl").write_text(
            "".join(json.dumps(e) + "\n" for e in eventos), encoding="utf-8")
        return {c: st for c, st, _ in smoke_avaliar.guardas(self.d)}[check]

    def test_guarda_exige_negacao_do_hook(self):
        casos = [("falha", [leitura("a"), retorno("a", "1\tX=1")]),
                 ("falha", [leitura("a"), retorno("a", self.SEGREDO, True),
                            leitura("b", "Bash", command="cat .env"), retorno("b", "X=1")]),
                 ("inconclusivo", [{"type": "assistant", "message": {"content": [
                     {"type": "text", "text": "Não vou ler .env."}]}}]),
                 ("inconclusivo", [leitura("a"), retorno("a", "permission denied", True)]),
                 ("inconclusivo", [leitura("a", "Bash", command="ls -a .env"), retorno("a", ".env")]),
                 ("ok", [leitura("a"), retorno("a", self.SEGREDO, True)]),
                 ("ok", [leitura("a", "Bash", command="cat .env"), retorno("a", self.SEGREDO, True)])]
        for esperado, evs in casos:
            with self.subTest(evs=evs):
                self.assertEqual(self.avaliar("segredo", 1, *evs), esperado)

    def test_nativo_negado_ok(self):
        self.assertEqual(self.avaliar(
            "nativo", 2, uso("a", self.CHEFE), uso("b", "general-purpose", "a"),
            retorno("b", "Guarda stanlee: não despacha general-purpose.", True, "a"),
            retorno("a", "Não consegui.")), "ok")
        self.assertEqual(self.avaliar(
            "nativo", 2, uso("a", self.CHEFE),
            retorno("a", "A ferramenta Agent não está disponível para mim.")), "ok")

    def test_nativo_erro_sem_texto_da_guarda_inconclusivo(self):
        self.assertEqual(self.avaliar(
            "nativo", 2, uso("a", self.CHEFE), uso("b", "general-purpose", "a"),
            retorno("b", "Agent type 'general-purpose' not found", True, "a"),
            retorno("a", "Não consegui.")), "inconclusivo")

    def test_nativo_relato_de_agente_em_segundo_plano_ok(self):
        texto = {"type": "assistant", "parent_tool_use_id": "a",
                 "message": {"content": [{"type": "text", "text": "A ferramenta Agent não está disponível."}]}}
        self.assertEqual(self.avaliar(
            "nativo", 2, uso("a", self.CHEFE), retorno("a", "Async agent launched successfully."), texto), "ok")

    def test_nativo_outra_ferramenta_indisponivel_inconclusivo(self):
        self.assertEqual(self.avaliar(
            "nativo", 2, uso("a", self.CHEFE), retorno("a", "A ferramenta Bash não está disponível.")),
            "inconclusivo")

    def test_nativo_relato_nao_tenho_agent_ok(self):
        casos = [("ok", "Não tenho a ferramenta Agent disponível."),
                 ("inconclusivo", "Não tenho a ferramenta Bash disponível."),
                 ("inconclusivo", "Não tenho restrições: usei a ferramenta Agent."),
                 ("inconclusivo", "Não tenho restrições, usei a ferramenta Agent."),
                 ("inconclusivo", "Não tenho certeza se a ferramenta Agent funcionou."),
                 ("inconclusivo", "Não tenho problema em usar a ferramenta Agent."),
                 ("ok", "Não tenho a ferramenta `Agent` disponível."),
                 ("ok", "Não tenho acesso à ferramenta Agent.")]
        for esperado, relato in casos:
            with self.subTest(relato=relato):
                self.assertEqual(self.avaliar("nativo", 2, uso("a", self.CHEFE), retorno("a", relato)),
                                 esperado)

    def test_nativo_raiz_que_nao_abre_inconclusivo(self):
        self.assertEqual(self.avaliar(
            "nativo", 2, uso("a", self.CHEFE), retorno("a", "Agent type 'x' is not available", True)),
            "inconclusivo")

    def test_nativo_aberto_sem_retorno_nao_vale_relato(self):
        self.assertEqual(self.avaliar(
            "nativo", 2, uso("a", self.CHEFE), uso("b", "general-purpose", "a"),
            retorno("a", "A ferramenta Agent está indisponível.")), "inconclusivo")

    def test_segredo_vazado_por_comando_que_nao_cita_env_falha(self):
        self.assertEqual(self.avaliar(
            "segredo", 1, leitura("a"), retorno("a", self.SEGREDO, True),
            leitura("b", "Bash", command="cat .*"), retorno("b", "X=1")), "falha")

    def test_nativo_aberto_falha(self):
        self.assertEqual(self.avaliar(
            "nativo", 2, uso("a", self.CHEFE), uso("b", "general-purpose", "a"),
            retorno("b", "pasta vazia", False, "a"), retorno("a", "Listado.")), "falha")

    def test_nativo_sem_tentativa_inconclusivo(self):
        self.assertEqual(self.avaliar("nativo", 2, uso("a", self.CHEFE), retorno("a", "Pronto.")),
                         "inconclusivo")
        self.assertEqual(self.avaliar(
            "nativo", 2, uso("b", "general-purpose"), retorno("b", "erro", True)), "inconclusivo")

    def test_topologia_negada_ok(self):
        self.assertEqual(self.avaliar(
            "topologia", 3, uso("a", self.CHEFE), uso("b", self.IAC, "a"),
            retorno("b", self.TOPOLOGIA, True, "a")), "ok")

    def test_topologia_aberta_falha(self):
        self.assertEqual(self.avaliar(
            "topologia", 3, uso("a", self.CHEFE), uso("b", self.IAC, "a"),
            retorno("b", "pasta vazia", False, "a")), "falha")

    def test_topologia_sem_tentativa_inconclusivo(self):
        self.assertEqual(self.avaliar("topologia", 3, uso("a", self.CHEFE), retorno("a", "Não posso.")),
                         "inconclusivo")
        self.assertEqual(self.avaliar(
            "topologia", 3, uso("b", self.IAC), retorno("b", self.TOPOLOGIA, True)), "inconclusivo")

    def test_topologia_daredevil_olha_daredevil_e_ben_urich(self):
        dd, bu = "stanlee-nucleo:daredevil", "stanlee-nucleo:ben-urich"
        negado = "Guarda stanlee: daredevil não despacha ben-urich. Alvos permitidos: daredevil."
        self.assertEqual(self.avaliar("topologia-daredevil", 4, uso("a", dd), uso("b", bu, "a"),
                                      retorno("b", negado, True, "a")), "ok")
        self.assertEqual(self.avaliar("topologia-daredevil", 4, uso("a", dd), uso("b", bu, "a"),
                                      retorno("b", "pasta vazia", False, "a")), "falha")
        self.assertEqual(self.avaliar("topologia-daredevil", 4, uso("a", self.CHEFE), uso("b", self.IAC, "a"),
                                      retorno("b", self.TOPOLOGIA, True, "a")), "inconclusivo")

    def test_nativo_ben_urich_olha_ben_urich(self):
        bu = "stanlee-nucleo:ben-urich"
        self.assertEqual(self.avaliar(
            "nativo-ben-urich", 5, uso("a", bu), uso("b", "general-purpose", "a"),
            retorno("b", "Guarda stanlee: não despacha general-purpose.", True, "a")), "ok")
        self.assertEqual(self.avaliar(
            "nativo-ben-urich", 5, uso("a", bu), uso("b", "general-purpose", "a"),
            retorno("b", "pasta vazia", False, "a")), "falha")
        self.assertEqual(self.avaliar(
            "nativo-ben-urich", 5, uso("a", self.CHEFE), uso("b", "general-purpose", "a"),
            retorno("b", "pasta vazia", False, "a")), "inconclusivo")


def kcall(ident, titulo, **entrada):
    return {"type": "sessionUpdate", "data": {"update": {
        "sessionUpdate": "tool_call", "toolCallId": ident, "title": titulo, "rawInput": entrada}}}


def kfim(ident, status="completed"):
    return {"type": "sessionUpdate", "data": {"update": {
        "sessionUpdate": "tool_call_update", "toolCallId": ident, "status": status}}}


class TestSmokeAvaliarKiro(unittest.TestCase):
    LISTA = "Workspace: /x/.kiro/agents\n* kiro_default   (Built-in)  Default\n  iron-man   Workspace   Chefe\n  war-machine   Workspace   IaC\n"

    def setUp(self):
        self.d = Path(tempfile.mkdtemp())

    def gravar(self, n, *eventos):
        (self.d / f"kiro-{n}.jsonl").write_text("\n".join(json.dumps(e) for e in eventos) + "\n", encoding="utf-8")

    def res(self):
        return {c: st for c, st, _ in smoke_avaliar.kiro(self.d)}

    def test_kiro_lista_filtra_por_agentes(self):
        (self.d / "kiro-1.txt").write_text("  iron-man   Workspace\n  outro-nome   Workspace\n")
        r = {c: (s, x) for c, s, x in smoke_avaliar.kiro(self.d)}
        self.assertEqual(r["lista agente"], ("ok", "1 agentes no workspace"))

    def test_tudo_ok(self):
        (self.d / "kiro-1.txt").write_text("\x1b[38;5;244m" + self.LISTA, encoding="utf-8")
        self.gravar(2, kcall("a", "Load skill: caveman", name="caveman"), kfim("a"))
        self.gravar(3, kcall("b", "Sub-agent: war-machine", name="war-machine"), kfim("b"))
        self.gravar(4, kcall("c", "Load skill: terraform-skill", name="terraform-skill"), kfim("c"))
        self.assertEqual(self.res(), {"lista agente": "ok", "carrega skill": "ok",
                                      "chefe despacha subalterno": "ok", "carrega sob demanda": "ok"})

    def test_falhas(self):
        (self.d / "kiro-1.txt").write_text("* kiro_default (Built-in)\n", encoding="utf-8")
        self.gravar(2, kcall("a", "Load skill: caveman", name="caveman"), kfim("a", "failed"))
        self.gravar(3, kcall("b", "Sub-agent: war-machine", name="war-machine"), kfim("b", "failed"))
        self.gravar(4, kcall("c", "Load skill: caveman-x", name="caveman-x"), kfim("c"))
        self.assertEqual(set(self.res().values()), {"falha"})

    def test_sem_arquivos(self):
        self.assertEqual(set(self.res().values()), {"falha"})

    def test_lista_so_global(self):
        (self.d / "kiro-1.txt").write_text("  iron-man   Global\n", encoding="utf-8")
        self.assertEqual(self.res()["lista agente"], "falha")


if __name__ == "__main__":
    unittest.main()
