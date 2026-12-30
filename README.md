# stanlee

Este é o StanLee; o repositório se chama `hq-ai`.

Um ecossistema de agentes de IA, neutro e agnóstico de runtime. Ele tem 25 agentes, divididos em 5 domínios, e cada um traz suas skills. Tudo é escrito uma vez, numa fonte neutra, e os adaptadores geram a versão de cada runtime.

- `agentes/<dominio>/<nome>.md`: definição neutra de cada agente (ver `ESQUEMA.md`).
- `skills/<skill>/SKILL.md`: skills próprias no padrão Agent Skills (ver `ORIGENS.md`).
- `dependencias.json`: skills de terceiro, instaladas da fonte original (ver [Dependências](#dependências)).
- `apoio-despachos.json`: despachos permitidos a agente de apoio.
- `guardas/`: hooks de segurança.
- `scripts/gerar.py --runtime claude|codex|kiro --saida DIR`: gera os adaptadores. Lista o que gerou em `DIR/.stanlee-gerado` e, ao regenerar, apaga só o que a geração anterior listou e esta não gerou.
- `scripts/verificar.py`: gate de termos.
- `instalacao/<runtime>.md`: como instalar em cada runtime.
- `CONTRIBUTING.md`: como contribuir e o gate público (testes, esquema e roteamento).

## Dependências

As skills de terceiro não vêm neste repo: instale da fonte original. O `scripts/gerar.py` confere se estão na pasta global do runtime e, faltando alguma, mostra os comandos e não gera nada.

`npx skills add <repo> --skill <skill> -g -a <claude-code|codex|kiro-cli> -y`, mais as flags extras da tabela.

⚠️ `npx skills add` instala o HEAD de cada fonte original, sem versão fixada: revise a skill antes de instalar. A exceção são as skills com `commit` e `sha256` em `dependencias.json`, já revisadas: instale com `<repo>@<commit>`, como nos comandos que o `scripts/gerar.py` mostra; se a cópia instalada diferir da revisada, ele avisa e segue.

| runtime | `-a` | instala em |
|---|---|---|
| claude | `claude-code` | `~/.claude/skills` |
| codex | `codex` | `~/.agents/skills` |
| kiro | `kiro-cli` | `~/.agents/skills` |

No Kiro, cada agente leva um resource `skill://~/.agents/skills/<s>/SKILL.md` para cada skill de terceiro que declara (fixa ou sob demanda), sem symlink; as próprias ficam em `.kiro/skills/`; o StanLee não instala nem confere `~/.kiro/skills`; se houver lá skill com o mesmo nome, o Kiro também a carrega.

| skill | repo | licença | flags extras |
|---|---|---|---|
| `brainstorming` | obra/superpowers | MIT | — |
| `finishing-a-development-branch` | obra/superpowers | MIT | — |
| `receiving-code-review` | obra/superpowers | MIT | — |
| `requesting-code-review` | obra/superpowers | MIT | — |
| `subagent-driven-development` | obra/superpowers | MIT | — |
| `systematic-debugging` | obra/superpowers | MIT | — |
| `test-driven-development` | obra/superpowers | MIT | — |
| `using-git-worktrees` | obra/superpowers | MIT | — |
| `verification-before-completion` | obra/superpowers | MIT | — |
| `writing-plans` | obra/superpowers | MIT | — |
| `caveman` | JuliusBrussee/caveman | Apache-2.0 | — |
| `accessibility` | addyosmani/web-quality-skills | MIT | — |
| `frontend-ui-engineering` | addyosmani/agent-skills | MIT | — |
| `documentation-and-adrs` | addyosmani/agent-skills | MIT | — |
| `code-review-and-quality` | addyosmani/agent-skills | MIT | — |
| `react-testing` | affaan-m/ECC | MIT | — |
| `terraform-skill` | antonbabenko/terraform-skill | Apache-2.0 | — |
| `istqb-test-design-techniques` | PramodDutta/qaskills | MIT | `--full-depth` |
| `finding-triage` | briiirussell/cybersecurity-skills | MIT | — |
| `threat-modeling` | briiirussell/cybersecurity-skills | MIT | — |
| `vuln-research` | briiirussell/cybersecurity-skills | MIT | — |
| `firewall-review` | transilienceai/communitytools | MIT | — |
| `hardening-linux-endpoint-with-cis-benchmark` | mukul975/Anthropic-Cybersecurity-Skills | Apache-2.0 | — |
| `hardening-docker-containers-for-production` | mukul975/Anthropic-Cybersecurity-Skills | Apache-2.0 | — |
| `deep-research-pro` | gleitoncampos/deep-research-pro | MIT | — |
| `adversarial-analysis-pro` | gleitoncampos/adversarial-analysis-pro | MIT | — |

## Agentes

Cada agente tem nome de personagem Marvel; a função está na `descricao`.

| agente | domínio | função |
|---|---|---|
| mister-fantastic | dev | backend |
| scarlet-witch | dev | frontend |
| she-hulk | dev | teste-frontend |
| wong | dev | doc-tecnica |
| ant-man | infra | container |
| bishop | infra | incidente |
| black-widow | infra | iam |
| colossus | infra | hardening |
| iron-man | infra | infra |
| shuri | infra | toolchain |
| ultron | infra | rede |
| war-machine | infra | iac |
| watcher | infra | observabilidade |
| ben-urich | nucleo | pesquisa |
| daredevil | nucleo | analise-adversarial |
| howard-the-duck | nucleo | custo |
| legion | nucleo | memoria |
| modok | nucleo | medicao |
| jessica-jones | qualidade | causa-raiz |
| living-tribunal | qualidade | qualidade |
| taskmaster | qualidade | plano-testes |
| black-cat | seguranca | proposta-pentest |
| luke-cage | seguranca | hardening-infra |
| nick-fury | seguranca | seguranca |
| sage | seguranca | vulnerabilidade |

## Aviso

StanLee é um projeto pessoal, não oficial, sem afiliação, endosso ou patrocínio da Marvel Entertainment ou da The Walt Disney Company. Nomes de personagens são marcas de seus titulares e aparecem só como identificadores de agente.

Licença: MIT (ver `LICENSE`).
