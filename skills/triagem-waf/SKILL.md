---
name: triagem-waf
description: Use quando o ultron (ou quem diagnostica bloqueio de acesso — "cliente não acessa", 403, VPN) precisar interpretar a regra de rede ou de WAF ativa e decidir se ela é a causa — modo Count, regra de host vs. path no load balancer, IP set, geo, security group. NÃO use para só localizar onde o log mora nem para a disciplina de conclusão por log, que são da `leitura-logs`.
---

# Triagem de WAF e rede

Achar a linha de log certa não fecha o diagnóstico: é preciso saber **o que aquela regra específica significa** para decidir se ela é a causa. Esta skill cobre essa lacuna.

## WAF em `Count` não bloqueia

É observação, não controle. Regra em modo `Count` combinando com o padrão do log **não é a causa** de um 403 — ela só registra, nunca barra. Confundir os modos é o erro mais comum de leitura de regra de WAF.

## Regra de host vs. path no load balancer

O Application Load Balancer roteia por regra de **host** (qual domínio) e de **path** (qual rota), em ordem de prioridade. Bloqueio "intermitente" costuma ser regra de path mal ordenada, não falha de infraestrutura: a requisição cai numa regra genérica antes de chegar na específica.

## IP set, geo, security group

- **IP set**: lista de endereços com ação associada (allow/block). Confira se o IP sob diagnóstico está dentro ou fora do set e se o set está anexado à regra que está sendo culpada.
- **Geo**: bloqueio por país/região. Cliente atrás de VPN corporativa pode sair por IP com geo inesperado, gerando falso positivo de bloqueio geográfico.
- **Security group**: regra de porta/protocolo/origem no nível de rede, abaixo do WAF. Bloqueio aqui nunca aparece no log do WAF, porque o tráfego nem chega a ele.

## Onde buscar e como concluir

Esta skill não repete onde o log mora nem a disciplina de conclusão: isso é da `leitura-logs`. Toda conclusão nomeia a linha de log que a sustenta.
