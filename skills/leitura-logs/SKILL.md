---
name: leitura-logs
description: >-
  Use ao interpretar um registro já escrito — log de aplicação, log da nuvem, run de CI que falhou,
  log de preview local —, ao decidir onde um tipo de log mora antes de consultar (inclusive WAF,
  load balancer e CDN), ao correlacionar deploy com erro, ou quando um "sem evidência" estiver
  prestes a virar conclusão. NÃO use para interpretar o que uma regra de WAF ou de rede significa
  (`triagem-waf`), para investigar ou mitigar incidente (bishop), nem para tratar dado pessoal ou secret
  achado no log (`privacidade-logs`).
---

# Ler registro e explicar o que aconteceu

## Onde cada registro mora

Errar a fonte produz **"sem evidência" que é busca malfeita, não ausência de causa** — e esse é o
engano mais caro do ofício, porque tem cara de conclusão.

| Registro | Mora em | Quem alcança |
|---|---|---|
| WAF, load balancer, CDN | **serviço de log da nuvem** (na AWS, CloudWatch), nunca na fonte de aplicação | ultron · watcher |
| Métrica e log de recurso durante incidente | serviço de log da nuvem | bishop · watcher |
| **Aplicação do produto** (erro, stack trace, callback) | a fonte de log de aplicação **declarada no prompt** (OpenSearch, Graylog, Datadog etc., conforme a instalação); **nunca o log da nuvem** | watcher, em leitura |
| Run de CI | o próprio provedor (`gh run view`) | watcher |
| Preview local | o arquivo que o ant-man produziu, por caminho explícito | watcher |

**Fonte atrás de VPN: avise antes de tentar.** Endpoint que só responde dentro da rede privada dá
timeout, não vazio — e timeout **não é ausência de registro**. Diga que o alcance depende de VPN e o
que ficaria provado com ela, em vez de concluir sobre a janela que não foi lida.

**A pergunta escolhe a fonte, não o hábito.** "O cliente foi barrado" é WAF ou load balancer, logo
log da nuvem. "A aplicação estourou" é a fonte de log de aplicação que veio no prompt. "O pipeline
quebrou" é run de CI. "A tela branca do preview" é o arquivo local. Procurar erro de aplicação no
log da nuvem devolve vazio, e o vazio parece resposta.

**Onde o log de aplicação mora é estado da instalação, não regra.** Migração troca o produto sem que
ninguém edite arquivo nenhum, e texto que afirma o estado de hoje passa a mentir calado. Por isso
esta tabela guarda o **estável** — a pergunta que cada registro responde —, e o **onde** (endpoint,
índice, stream) vem no prompt, como já vêm caminho de log, conta e região. Exceção única, porque não
é escolha de ninguém: log de WAF, load balancer e CDN gerenciados só existe no serviço de log da nuvem.

⚠️ **Documentar a fonte não concede acesso a ela.** Quem alcança cada linha desta tabela está
declarado no arquivo do agente. Fonte fora do seu alcance se declara como tal — nunca se substitui
por correlação com o que você enxerga.

⚠️ **Fonte autenticada: a credencial nunca entra no comando.** Nem usuário:senha em `argv`, nem
token literal em header, nem `-v`/`--trace`. A forma está na `privacidade-logs`.

## Nenhum run não é run vermelho

Antes de explicar por que um pipeline quebrou, **conte os runs**. Zero run e run reprovado aparecem
quase iguais na interface da plataforma, e os consertos são opostos:

```bash
gh run list --repo <org>/<repo> --commit <sha-completo> --json databaseId --jq length
```

⚠️ **O SHA vai inteiro, com os 40 caracteres.** Abreviado, o comando devolve zero mesmo havendo run.

Zero = o evento nunca nasceu, não há log e não vai haver. Um ou mais com `conclusion: failure` =
rodou e reprovou, e aí sim há log para ler. Sem essa contagem, "não achei registro" é busca malfeita
com cara de conclusão.

**Três causas de zero, e só a primeira é defeito:**

| Causa | Como reconhecer | Conserto |
|---|---|---|
| Ref de merge do PR envelhecida: a base andou, a branch ficou parada, e sem ref atual não há evento | branch sem commit há dias, base com commits novos | trazer a base para dentro da branch — o merge materializa a ref e o evento nasce |
| Base do PR não é a branch que o workflow escuta em `on: pull_request: branches:` | o `branches:` do workflow não casa com a base do PR | nenhum: é o desenho. Resolve sozinho quando o PR-base mergeia e a plataforma refaz o alvo |
| O workflow não existe no commit avaliado | arquivo ausente na base | não é diagnóstico de registro |

⚠️ **"Dá para mergear" não é "o evento foi disparado".** O campo `mergeable` do PR diz que a
plataforma **calcula** a mesclagem como possível; não diz que a ref de merge está materializada e
atual. Ele vale igual no PR que rodou e no que não rodou — é invariante à hipótese, e **sinal
invariante não separa nada**.

## Conclusão só com log real, nunca por dedução

"Deve ser X" sem ter lido a linha que sustenta X nesta mesma passada não é diagnóstico — é palpite
com formato de diagnóstico. Toda conclusão nomeia a evidência que a sustenta.

## Correlação temporal deploy × erro

Quando a pergunta é "o que mudou perto da hora em que quebrou", a janela de leitura se ancora no
timestamp do deploy (ou do evento equivalente), não num intervalo arbitrário. Janela errada produz
"sem evidência" que é busca malfeita, não ausência de causa.

## Caminho explícito, nunca varredura para achar

Quem aciona o agente entrega o caminho exato do log. Varrer o disco à procura de "algum log
relevante" não é o método — é o oposto dele. Caminho ausente: parar e pedir.

## Secret em log — só o nome da chave

Reportar *"a chave `X` aparece em claro no log em `<caminho>`"* — nunca o valor, nem truncado, nem
mascarado à mão. Quem lê o log que se aponta tem o valor à mão na hora seguinte. A regra completa de
secret e de dado pessoal em log é da `privacidade-logs`.

## Fronteira com `triagem-waf`

Esta skill responde **onde está o registro, e o que ele diz**. A `triagem-waf` responde **o que uma
regra de rede/WAF específica significa**. Fonte de conhecimento aqui: log da nuvem, fonte de log de
aplicação, log de run, log local — nunca WAF, load balancer, IP set ou security group em si, que são
domínio do ultron.
