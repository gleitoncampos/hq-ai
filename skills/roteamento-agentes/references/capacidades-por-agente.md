# Capacidades, skills e entregável por agente

Consulta pontual. As consequências de roteamento já estão na §1 do `SKILL.md` — venha aqui só para o
dado exato de um agente. A fonte de verdade das tools é o frontmatter do agente; esta tabela registra
o que a tool faz e se é leitura ou escrita, nunca quantidade de tools (muda e o texto mente calado).

**Despacho:** chefe alcança o que está em `despacho-de-dominio.md`, "Alcance padrão". Apoio não
despacha, salvo `modok` → `howard-the-duck` e a instância de si do `ben-urich` e do `daredevil`:
devolve a quem o acionou.

`caveman` e `protocolo-agentes` são transversais (quase todos carregam) e ficam omitidas.

## Núcleo

| Agente | Escreve arquivo? | `Bash` | Skills | Entregável |
|---|---|---|---|---|
| `legion` | Sim — nota do projeto, spec/plano que um chefe entrega em anexos, item na caixa de entrada; nunca a área de revisão nem a lista de tarefas | — | `dossie-projeto` | Nota do projeto atualizada (retomada reescrita, o resto append); status consolidado |
| `howard-the-duck` | Sim — só o registro de custo | — | `registro-custo` | Entrada no registro + veredito de custo |
| `modok` | Não — entrega o pacote ao `howard-the-duck` | Sim | `medir-consumo`; sob demanda: `registro-custo` | Pacote de consumo (tokens brutos, ponderados, atividades por agente) |
| `ben-urich` | Sim — notas, evidência e relatório só no caminho que quem aciona declarar | — | `deep-research-pro` | Relatório de pesquisa com conclusão calibrada, conflitos, lacunas e consumo |
| `daredevil` | Não — ledger e relatório na resposta | — | `adversarial-analysis-pro` | Relatório adversarial com veredito calibrado e `LACUNA FACTUAL` quando faltar fato |

## Desenvolvimento

| Agente | Escreve arquivo? | `Bash` | Skills | Entregável |
|---|---|---|---|---|
| `scarlet-witch` (C) | Sim | Sim | `roteamento-agentes`, `frontend-ui-engineering`; sob demanda: `accessibility`, `arquitetura-frontend`, `code-review-and-quality`, `documentacao-visual-as-is`, `finishing-a-development-branch`, `react-testing`, `receiving-code-review`, `servicos-frontend`, `systematic-debugging`, `test-driven-development`, `using-git-worktrees`, `verification-before-completion` | Código de tela/componente com teste que falhou primeiro; ou capturas AS-IS |
| `mister-fantastic` (C) | Sim | Sim | `roteamento-agentes`, `test-driven-development`; sob demanda: `verification-before-completion`, `receiving-code-review`, `using-git-worktrees`, `finishing-a-development-branch` | Código de API/serviço com teste que falhou primeiro |
| `she-hulk` | Só teste, setup e fixture | Sim | `test-driven-development`, `react-testing`, `verification-before-completion`; sob demanda: `arquitetura-frontend` | Teste rodado e **vermelho pelo motivo certo**, com a saída do runner |
| `wong` | Não — escreve na wiki | Sim | `documentation-and-adrs` | Link do documento técnico + resumo para a descrição do PR |

## Qualidade

| Agente | Escreve arquivo? | `Bash` | Skills | Entregável |
|---|---|---|---|---|
| `living-tribunal` (C) | Só o diário da sessão | Sim | `auditoria-qa-interface`, `roteamento-agentes`, `verification-before-completion` | Aprovado/reprovado + desvios, cada um com evidência |
| `jessica-jones` | Não — laudo | Só leitura de diagnóstico | `systematic-debugging`, `verification-before-completion` | Causa raiz com arquivo e linha, reprodução (comando e saída), correção e teste de regressão **em texto**, sinal de padrão sistêmico. Sem reprodução, **HIPÓTESE** na primeira linha |
| `taskmaster` | Não — cria o item de teste no tracker, após confirmação | — | `istqb-test-design-techniques` | Casos de teste (detalhado ou alto nível) + casos em aberto |

## Infraestrutura

| Agente | Escreve arquivo? | `Bash` | Skills | Entregável |
|---|---|---|---|---|
| `iron-man` (C) | Só o diário da sessão — é gate | Só leitura | `roteamento-agentes`, `revisao-iac`, `verification-before-completion`; sob demanda: `brainstorming`, `privacidade-logs`, `requesting-code-review`, `subagent-driven-development`, `systematic-debugging`, `terraform-skill`, `writing-plans` | Veredito aprovado/reprovado com evidência; spec e plano em texto, gravados pelo `legion` |
| `shuri` | Não — detecta e propõe | Só leitura | `privacidade-logs` | Delta entre o que o projeto declara e o que o host tem + parâmetros de build + comando de instalação **proposto** |
| `war-machine` | Sim — tfvars, workflow, role e config de deploy, só em caminho declarado no prompt | `plan`/`validate`; `import` com confirmação | `terraform-skill`, `privacidade-logs` | `plan` lido, arquivos escritos, `import` seguido de `plan` |
| `colossus` | Não — diff em texto | Não | `hardening-ci` | Diff de hardening proposto + achado obrigatório sobre todo workflow que o `war-machine` escreveu (o veredito é do `iron-man`) |
| `ultron` | Não | Só leitura | `triagem-waf`, `leitura-logs`, `privacidade-logs` | Em qual das cinco camadas o acesso morre — nome, caminho, porta, destino ou regra — sustentado em log real, com ajuste proposto |
| `watcher` | Não | Leitura de run de CI, logs da nuvem e da fonte nomeada no prompt | `leitura-logs`, `privacidade-logs` | Por que o build ou o run quebrou, lido de log |
| `black-widow` | Não | Só leitura de identidade | `privacidade-logs` | Quem pode fazer o quê e quem fez: principal, permissão, documento e `Statement`, uso registrado, ajuste proposto em texto |
| `ant-man` | Sim — Dockerfile, compose, config de dev-server, nunca `src/` | Mutável só em localhost | `privacidade-logs` | URL do preview em localhost, log persistido e estado lido com `ps`/`inspect`/`logs` |
| `bishop` | Só o postmortem | Só leitura | `systematic-debugging`, `verification-before-completion`, `privacidade-logs` | Causa raiz, correção proposta **no IaC**, postmortem |

## Segurança

| Agente | Escreve arquivo? | `Bash` | Skills | Entregável |
|---|---|---|---|---|
| `nick-fury` (C) | Só o diário da sessão | — | `roteamento-agentes`, `finding-triage`, `verification-before-completion`; sob demanda: `threat-modeling` | Prioridade (Track, Track*, Attend, Act) com o motivo; propostas dos apoios sem edição |
| `sage` | Só o catálogo de versões, fora de repositório | Só leitura: consulta de CVE, comando de medição do catálogo e checagem de caminho e data | `catalogo-versoes`, `fontes-cve`; sob demanda: `vuln-research`, `privacidade-logs` | `VULNERÁVEL`, `NENHUM AVISO ENCONTRADO` ou `INCONCLUSIVO`, com versão, data da medição, fontes e lacunas |
| `luke-cage` | Não — proposta em texto | — | `hardening-infra`; sob demanda: `firewall-review`, `hardening-linux-endpoint-with-cis-benchmark`, `hardening-docker-containers-for-production` | Hardening proposto sobre export **limpo** ou, em Linux, Dockerfile e compose, sobre as respostas da pessoa, com risco e reversão (a revisão é do `iron-man`) |
| `black-cat` | Não — texto | — | `proposta-pentest` | Proposta de pentest e ficha do ARTEX; sem dono do alvo ou autorização, `NÃO EXECUTAR` |

## Notas de precisão

- **Ferramenta de design:** todos só leem.
- **Despacho pelo nome registrado** (`<plugin>:<nome>` onde o ambiente exigir): nome curto pode não
  resolver em sessão com chefe fixado, e a falha é a mesma para qualquer nome.
