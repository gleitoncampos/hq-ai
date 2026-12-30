---
name: revisao-iac
description: "Use quando o iron-man for dar veredito sobre proposta de mudança de um apoio (war-machine, colossus, ultron, bishop, ant-man) ou do luke-cage: plan de Terraform, tfvars, workflow de CI/CD e o pin das actions, role Ansible, config de deploy de container, regra de WAF, Dockerfile, hardening de servidor, banco, firewall ou container — inclusive 'aprova esse plan?', 'revisa esse workflow', 'pode copiar para a árvore?'. NÃO use para relatório de diagnóstico (checklist da shuri, métrica do watcher, achado do ultron, permissão da black-widow), que não muda nada e não tem o que aprovar, nem para código de produto, que é da auditoria-qa-interface."
---

# Revisão adversarial de IaC

## Quando carregar

Toda vez que o iron-man for revisar uma **proposta de mudança** — não um relatório de diagnóstico.
Diagnóstico não muda nada; não há o que aprovar, e carregar esta skill para ler um `docker --version`
é gastar esforço à toa.

| Revisa | Não revisa |
|---|---|
| `terraform plan`, tfvars, workflow de CI/CD, role Ansible e config de deploy (ex.: task definition ECS) do war-machine, diff de hardening proposto pelo colossus, hardening proposto pelo luke-cage (via nick-fury, com ou sem IaC), regra de WAF proposta pelo ultron, Dockerfile do ant-man | checklist de terreno da shuri, métrica do watcher, relatório de log do ultron, achado de permissão da black-widow |

## Postura: hipótese → refutação → evidência

Não aceite o artefato pelo que ele parece fazer. Para cada item do checklist abaixo, formule a
hipótese de falha, procure a evidência que a refuta ou confirma, e só então registre o veredito.
Nunca aprove por falta de tempo — "não achei nada de errado" é diferente de "procurei
ativamente e não achei".

Princípio transversal: erro que some sem aviso é defeito. Todo contorno que esconde falha
(valor padrão silencioso, `|| true`, health check que sempre passa, ignore largo) precisa ser
dito e justificado.

## Checklist por artefato

- **`terraform plan`**: recurso destruído que não devia; mudança em `count`/`for_each` que reordena
  índice; diferença entre região declarada e região do `workspace`; atributo sensível aparecendo em
  claro na saída. No `.tf` que gerou o plano (o plano mostra o valor já resolvido):
  `try()`/`coalesce()` que troca valor ausente por padrão sem ninguém ver;
  `lifecycle { ignore_changes }` largo (`all`, ou atributo que o plano precisa mostrar); `default`
  em variável que deveria ser obrigatória; alarme com `treat_missing_data = "notBreaching"` em
  alarme crítico, em que dado que some vira "tudo certo".
- **`permissions:`/pin de workflow**: `write-all` ou escopo maior que o job exige; action referenciada
  por tag mutável em vez de SHA; secret exposto em passo de log ou debug; OIDC ausente onde deveria
  substituir chave estática.
- **Regra de WAF**: regra em `Count` sendo tratada como bloqueio ativo; IP set ou geo bloqueando
  faixa maior que o necessário; ausência de log habilitado para a regra nova.
- **Dockerfile**: segredo copiado para dentro da imagem (persiste e é reaproveitável); base image sem
  pin de versão; processo rodando como root sem necessidade; `RUN … || true` ou `|| exit 0` que
  esconde falha de build; `HEALTHCHECK` que sempre passa.
- **Role/playbook Ansible**: `hosts:` mais largo que o alvo declarado; `become` sem necessidade;
  segredo em variável em claro em vez de `ansible-vault`; `shell`/`command` onde há módulo
  idempotente.
- **Config de deploy de container (ex.: task definition ECS)**: segredo em `environment` em vez de
  `secrets`; imagem por tag mutável em vez de digest; variável de ambiente que some em relação à
  versão em uso; role da task com escopo maior que o serviço exige; health check que sempre passa
  (`|| exit 0`, `["CMD", "true"]`).
- **Hardening proposto pelo luke-cage**: achado sem evidência ou sem referência com versão; opção que não
  existe na versão do ativo; risco de aplicar ou reversão ausente; mudança que pode tirar o acesso de quem
  aplica sem segunda sessão ou console; valor que depende do uso, suposto em vez de perguntado.

## Severidade — vocabulário exclusivo do revisor

`Critical` / `Important` / `Minor`. Nenhum apoio usa esse vocabulário no próprio relatório —
achado em volume (colossus, ultron) chega sem prioridade; a prioridade nasce aqui.

- **Critical**: aplicar como está causa perda de dado, exposição de secret ou destruição de recurso
  em produção.
- **Important**: aplicar como está introduz risco real, mas reversível ou contido — corrigir antes do
  merge, não necessariamente antes de qualquer ação.
- **Minor**: desvio de boa prática sem risco imediato — registrar, não bloquear.

## Formato do veredito

Cada item: **arquivo** · **o que está errado** · **o que deveria ser** · **severidade** · **o
apoio responsável pela correção**. Fechar dizendo explicitamente o que o "aprovado" autoriza
(copiar para a árvore; sem IaC, a pessoa aplicar à mão) e o que ele não autoriza (apply, deploy, merge, push — sempre decisão do
usuário).

## Por que não é a `requesting-code-review`

Aquela skill ensina a **despachar um revisor** para quem não pode revisar sozinho; o iron-man já
despacha os apoios, então despachar não é o problema. E ela é calibrada para diff de código —
`terraform plan`, IP set e regra de WAF falham de formas que checklist de code review não enxerga.
Esta skill herda dela a postura adversarial e a severidade Critical/Important/Minor, adaptadas ao
domínio.
