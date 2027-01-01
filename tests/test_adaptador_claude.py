import json
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
sys.path.insert(0, str(RAIZ))
import esquema  # noqa: E402
from adaptadores import claude  # noqa: E402


def ag(nome, dominio="infra", capacidades=(), despacha=(), nivel="medio", skills=(), sob_demanda=()):
    return esquema.Agente(caminho=Path(f"{dominio}/{nome}.md"), nome=nome, dominio=dominio,
                          papel="apoio", descricao="x. NÃO use para y.", nivel=nivel,
                          skills=list(skills), skills_sob_demanda=list(sob_demanda),
                          capacidades=list(capacidades),
                          despacha=list(despacha), corpo="corpo\n")


def arvore(base, arquivos):
    for caminho, texto in arquivos.items():
        p = Path(base) / caminho
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding="utf-8")


def deuses():
    return [ag("heroi-a", "nucleo", skills=["plano"]), ag("heroi-b", "dev", skills=["revisao", "escrita"])]


def frontmatter(texto):
    _, bloco, _ = texto.split("---\n", 2)
    return dict(l.split(": ", 1) for l in bloco.splitlines() if ": " in l)


class TestAdaptadorClaude(unittest.TestCase):
    def test_marketplace_5_plugins(self):
        saida = Path(tempfile.mkdtemp())
        claude.gerar(esquema.carregar_todos(RAIZ / "agentes"), RAIZ / "skills", saida)
        m = json.loads((saida / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(m["name"], "stanlee")
        self.assertEqual(len(m["plugins"]), 5)
        self.assertEqual(len(list(saida.glob("stanlee-*/agents/*.md"))), 25)

    def test_tools_mapeadas(self):
        fm = frontmatter(claude.agente_md(ag("heroi-a", capacidades=["leitura", "shell"]), {}))
        self.assertEqual(fm["tools"], "Read, Grep, Glob, Bash")

    def test_despacho_qualificado(self):
        dominios = {"heroi-a": "infra", "heroi-b": "qualidade"}
        fm = frontmatter(claude.agente_md(ag("heroi-a", capacidades=["despacho"], despacha=["heroi-b"]), dominios))
        self.assertEqual(fm["tools"], "Agent(stanlee-qualidade:heroi-b)")

    def test_instancia_de_si_com_id_qualificado(self):
        texto = claude.agente_md(ag("heroi-a", "nucleo", capacidades=["despacho"], despacha=["heroi-a"]),
                                 {"heroi-a": "nucleo"})
        self.assertIn('`subagent_type: "stanlee-nucleo:heroi-a"`', texto.split("---\n", 2)[2])

    def test_sem_instancia_de_si_sem_id(self):
        texto = claude.agente_md(ag("heroi-a", capacidades=["despacho"], despacha=["heroi-b"]),
                                 {"heroi-a": "infra", "heroi-b": "dev"})
        self.assertNotIn("subagent_type", texto)

    def test_despacho_nativo_sem_prefixo(self):
        fm = frontmatter(claude.agente_md(ag("heroi-a", capacidades=["despacho"], despacha=["general-purpose"]), {}))
        self.assertEqual(fm["tools"], "Agent(general-purpose)")

    def test_conector_sem_tools(self):
        dominios = {"heroi-a": "infra", "heroi-b": "infra", "heroi-c": "infra"}
        fm = frontmatter(claude.agente_md(
            ag("heroi-a", capacidades=["leitura", "despacho", "conector:design"], despacha=["heroi-b"]), dominios))
        self.assertNotIn("tools", fm)
        negadas = fm["disallowedTools"]
        for t in ("Write", "Edit", "Bash", "WebFetch", "WebSearch"):
            self.assertIn(t, negadas)
        self.assertNotIn("Read", negadas.split(", "))

    def test_conector_com_despacho_nao_nega_agent_especificado(self):
        # Em disallowedTools, `Agent(x)` remove a ferramenta Agent inteira; a topologia fica na guarda.
        dominios = {"heroi-a": "infra", "heroi-b": "infra"}
        negadas = frontmatter(claude.agente_md(
            ag("heroi-a", capacidades=["despacho", "conector:design"], despacha=["Explore"]),
            dominios))["disallowedTools"]
        self.assertEqual([t for t in negadas.split(", ") if t == "Agent" or t.startswith("Agent(")], [])
        for t in ("ListAgents", "SendMessage"):
            self.assertIn(t, negadas.split(", "))

    def test_gerar_grava_topologia(self):
        saida = Path(tempfile.mkdtemp())
        agentes = esquema.carregar_todos(RAIZ / "agentes")
        claude.gerar(agentes, RAIZ / "skills", saida)
        topologia = json.loads((saida / "stanlee-nucleo/hooks/topologia.json").read_text())
        self.assertEqual(topologia, {a.nome: a.despacha for a in agentes})

    def test_instancia_de_si_herda_recorte(self):
        saida = Path(tempfile.mkdtemp())
        agentes = esquema.carregar_todos(RAIZ / "agentes")
        claude.gerar(agentes, RAIZ / "skills", saida)
        dd = frontmatter((saida / "stanlee-nucleo/agents/daredevil.md").read_text())["tools"].split(", ")
        bu = frontmatter((saida / "stanlee-nucleo/agents/ben-urich.md").read_text())["tools"].split(", ")
        for t in ("Write", "Edit", "Bash", "WebFetch", "WebSearch"):
            self.assertNotIn(t, dd)
        self.assertEqual([t for t in dd if t.startswith("Agent")], ["Agent(stanlee-nucleo:daredevil)"])
        for t in ("WebFetch", "WebSearch", "Write"):
            self.assertIn(t, bu)
        self.assertNotIn("Bash", bu)
        self.assertEqual([t for t in bu if t.startswith("Agent")], ["Agent(stanlee-nucleo:ben-urich)"])
        topologia = json.loads((saida / "stanlee-nucleo/hooks/topologia.json").read_text())
        self.assertEqual((topologia["ben-urich"], topologia["daredevil"]), (["ben-urich"], ["daredevil"]))

    def test_marketplace_tem_description(self):
        saida = Path(tempfile.mkdtemp())
        claude.gerar(esquema.carregar_todos(RAIZ / "agentes"), RAIZ / "skills", saida)
        self.assertTrue(json.loads((saida / ".claude-plugin/marketplace.json").read_text())["description"])

    def test_conector_sem_despacho_nega_agent(self):
        fm = frontmatter(claude.agente_md(ag("heroi-a", capacidades=["leitura", "conector:design"]), {}))
        negadas = fm["disallowedTools"].split(", ")
        for t in ("Agent", "ListAgents", "SendMessage"):
            self.assertIn(t, negadas)

    def test_skills_liberam_skill(self):
        fm = frontmatter(claude.agente_md(ag("heroi-a", capacidades=["leitura"], skills=["caveman"]), {}))
        self.assertEqual(fm["tools"], "Read, Grep, Glob, Skill")
        self.assertEqual(fm["skills"], "caveman")

    def test_sob_demanda_sem_preload(self):
        fm = frontmatter(claude.agente_md(ag("heroi-a", capacidades=["leitura"], sob_demanda=["caveman"]), {}))
        self.assertEqual(fm["tools"], "Read, Grep, Glob, Skill")
        self.assertNotIn("skills", fm)

    def test_skill_so_sob_demanda_tem_dono(self):
        agentes = [ag(n, sob_demanda=["terraform-skill"]) for n in ("heroi-a", "heroi-b")]
        self.assertEqual(claude._dono_da_skill(agentes)["terraform-skill"], "infra")

    def test_skill_citada_pelo_nucleo_vai_para_o_nucleo(self):
        agentes = [ag("heroi-a", "nucleo", skills=["plano"]), ag("heroi-b", "dev", skills=["worktree"])]
        textos = {"plano": "Use superpowers:worktree antes.", "worktree": "x"}
        self.assertEqual(claude._dono_da_skill(agentes, textos)["worktree"], "nucleo")

    def test_citacao_em_cascata(self):
        agentes = [ag("heroi-a", "nucleo", skills=["a"]), ag("heroi-b", "dev", skills=["b"]),
                   ag("heroi-c", "infra", skills=["c"])]
        dono = claude._dono_da_skill(agentes, {"a": "ver `b`", "b": "ver `c`", "c": "x"})
        self.assertEqual((dono["b"], dono["c"]), ("nucleo", "nucleo"))

    def test_citacao_exige_limite_de_palavra(self):
        agentes = [ag("heroi-a", "nucleo", skills=["plano"]), ag("heroi-b", "dev", skills=["worktree"])]
        textos = {"plano": "ver x-worktree-y", "worktree": "x"}
        self.assertEqual(claude._dono_da_skill(agentes, textos)["worktree"], "dev")

    def test_citacao_fora_do_nucleo_nao_move(self):
        agentes = [ag("heroi-a", "dev", skills=["a"]), ag("heroi-b", "infra", skills=["b"])]
        dono = claude._dono_da_skill(agentes, {"a": "ver `b`", "b": "x"})
        self.assertEqual(dono, {"a": "dev", "b": "infra"})

    def test_skill_sem_uso_por_agente_propaga_citacao(self):
        agentes = [ag("heroi-b", "dev", skills=["worktree"])]
        textos = {"solta": "ver `worktree`", "worktree": "x"}
        self.assertEqual(claude._dono_da_skill(agentes, textos)["worktree"], "nucleo")

    def _textos_de(self, arquivos):
        skills = Path(tempfile.mkdtemp())
        arvore(skills, arquivos)
        textos = claude._textos(skills)
        return textos, claude._dono_da_skill(deuses(), textos)

    def test_auxiliar_link_relativo_move(self):
        _, dono = self._textos_de({"plano/SKILL.md": "x", "plano/references/r.md": "[c](../../revisao/c.md)",
                                   "revisao/SKILL.md": "x"})
        self.assertEqual(dono["revisao"], "nucleo")

    def test_auxiliar_superpowers_move(self):
        _, dono = self._textos_de({"plano/SKILL.md": "x", "plano/t.md": "(superpowers:escrita)",
                                   "escrita/SKILL.md": "x"})
        self.assertEqual(dono["escrita"], "nucleo")

    def test_auxiliar_mencao_solta_nao_move(self):
        _, dono = self._textos_de({"plano/SKILL.md": "x", "plano/references/r.md": "ver revisao e escrita",
                                   "revisao/SKILL.md": "x", "escrita/SKILL.md": "x"})
        self.assertEqual((dono["revisao"], dono["escrita"]), ("dev", "dev"))

    def test_auxiliar_ignora_alvo_que_nao_e_skill(self):
        textos, dono = self._textos_de({
            "plano/SKILL.md": "x", "revisao/SKILL.md": "x", "escrita/SKILL.md": "x",
            "plano/references/r.md": "[a](../../README.md) [b](../../nada/x.md)"})
        self.assertEqual(set(textos), {"plano", "revisao", "escrita"})
        self.assertNotIn("nada", textos["plano"])
        self.assertEqual((dono["revisao"], dono["escrita"]), ("dev", "dev"))

    def test_skill_md_continua_por_mencao(self):
        _, dono = self._textos_de({"plano/SKILL.md": "use revisao", "revisao/SKILL.md": "x"})
        self.assertEqual(dono["revisao"], "nucleo")

    def test_gerar_poe_skill_citada_no_plugin_nucleo(self):
        base = Path(tempfile.mkdtemp())
        arvore(base, {"skills/plano/SKILL.md": "x", "skills/plano/references/r.md": "[c](../../revisao/c.md)",
                      "skills/revisao/SKILL.md": "x", "skills/revisao/c.md": "x",
                      "guardas/guarda-segredo.mjs": "", "guardas/guarda-despacho.mjs": ""})
        claude.gerar(deuses(), base / "skills", base / "dist")
        self.assertTrue((base / "dist/stanlee-nucleo/skills/revisao/c.md").is_file())
        self.assertFalse((base / "dist/stanlee-dev/skills/revisao").exists())

    def test_nivel_modelo(self):
        for nivel, modelo in (("rapido", "haiku"), ("medio", "sonnet"), ("forte", "opus")):
            self.assertEqual(frontmatter(claude.agente_md(ag("heroi-a", nivel=nivel), {}))["model"], modelo)

    def test_json_valido(self):
        saida = Path(tempfile.mkdtemp())
        claude.gerar(esquema.carregar_todos(RAIZ / "agentes"), RAIZ / "skills", saida)
        for p in saida.glob("stanlee-*/.claude-plugin/plugin.json"):
            d = json.loads(p.read_text())
            self.assertEqual(d["license"], "MIT")
            if d["name"] == "stanlee-nucleo":
                self.assertNotIn("dependencies", d)
                for h in d["hooks"]["PreToolUse"]:
                    g = h["hooks"][0]["command"].split("/hooks/")[1].rstrip('"')
                    self.assertTrue((p.parent.parent / "hooks" / g).is_file(), g)
                self.assertEqual({h["matcher"] for h in d["hooks"]["PreToolUse"]},
                                 {"Read|Edit|Write|Grep|Bash", "Agent|Task"})
            else:
                self.assertEqual(d["dependencies"], ["stanlee-nucleo"])

    def test_skill_em_um_so_plugin(self):
        saida = Path(tempfile.mkdtemp())
        claude.gerar(esquema.carregar_todos(RAIZ / "agentes"), RAIZ / "skills", saida)
        nomes = [p.parent.name for p in saida.glob("stanlee-*/skills/*/SKILL.md")]
        self.assertEqual(len(nomes), len(set(nomes)))
        self.assertEqual(set(nomes), {p.parent.name for p in (RAIZ / "skills").glob("*/SKILL.md")})


if __name__ == "__main__":
    unittest.main()
