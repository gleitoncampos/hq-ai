---
name: ciclo-vida-cliente
description: >-
  Use quando alguém pedir a análise completa de um cliente específico, do começo ao fim, juntando
  o que as leituras de onboarding, jornada, saúde e relacionamento já produziram — "com base nas
  skills, traga uma análise completa do cliente X". Também quando a pergunta for sobre o que veio
  antes do contrato (prospecção, POC, RevOps) ou sobre encerramento e cancelamento, ou quando o
  cliente tiver mais de um produto contratado e for preciso ver cada um na sua etapa. NÃO use para
  ler saúde técnica (`saude-cliente`), mapear jornada (`jornada-cliente`) nem classificar estágio
  de relacionamento.
---

# Ciclo de vida do cliente — multiproduto

## Norte

Panorama completo de um cliente do início ao fim, cruzando os produtos que ele contratou. As outras leituras veem um pedaço cada; esta compila.

## Escopo: uma linha do tempo por produto

Um cliente pode ter mais de um produto contratado, em etapas diferentes. A saída é uma linha do tempo **por produto contratado**, nunca uma etapa única para o cliente inteiro (etapa única mentiria: ele pode estar em retenção num produto e nem ter contratado outro).

- Cada linha abre na levantada de mão e fecha no cancelamento efetivo daquele produto.
- Renovação, mesmo com condições novas, é checkpoint dentro da mesma linha, nunca linha nova.

## Escopo: consome, nunca recomputa

Compiladora no topo da cadeia, não mais uma leitura técnica. Cada etapa consulta e resume o que a leitura dona já produziu:

- Onboarding e Adoção → leitura de onboarding do produto, quando existir.
- Retenção e Suporte → `jornada-cliente` + `saude-cliente` + leitura de relacionamento/estágio, quando existir.
- Atração/Descoberta, Consideração e Teste, Aquisição → sem dona; fonte proposta é RevOps.
- Encerramento → sem dona; fonte é o motivo de cancelamento, de onde vier (CS, comercial, contrato).

Seis etapas, com o que cobrem e a fonte de cada uma: `references/etapas.md`.

## Quando usar

Sob demanda, quando alguém pede a análise de um cliente específico. Não roda periodicamente sozinha.

## Acesso a dado

- Fonte: o que for informado ou colado na conversa, ou já registrado em análises anteriores do cliente, quando existirem.
- Sem fonte e sem histórico, devolve só o que conseguiu acessar. Nunca completa lacuna com achismo: sem onde validar, é achismo.
- Nas etapas 1-3 a fonte será quase sempre relatada (não há telemetria antes de produção). Isso não é licença para inventar confiança técnica.
- Se um dia houver consulta direta a bases (RevOps, BI), aplicar menor privilégio: só o necessário daquele cliente, nunca o sistema inteiro.

## Papel na decisão — diagnóstico, não prescrição

Aponta fato observado (ex.: "produto X nunca foi oferecido para a área Y do cliente"). Não decide nem sugere expansão; quem avalia se há dor real e decide agir é CS/Comercial.

## Achado de cliente x achado de produto

Padrão de motivo de encerramento que se repete em mais de um cliente deixa de ser sobre um cliente: vai para o registro de achados de produto compartilhado com `saude-cliente`, nunca fica preso na análise de um cliente só.

## Formato de saída (provisório)

Tabela por produto: Etapa | Aplicação prática no cliente | Evento técnico e ponto de atenção (atrito + ação). Exemplo e pontos em aberto: `references/formato-de-saida.md`.

## O que NÃO entra

- Recomputar leitura técnica que outra skill já faz.
- Decisão ou sugestão de expansão comercial.
- Nome ou dado sensível de cliente: vive fora da skill.

## Em aberto — não decidir por conta própria

Como o acesso a RevOps e outros sistemas será liberado; se o registro de análises por cliente é a mesma camada de memória das leituras de jornada e onboarding; quem é a fonte do motivo de encerramento; formato exato de saída, ainda sem teste com caso real.
