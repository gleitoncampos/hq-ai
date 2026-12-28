---
name: mapeamento-dependencias
description: Use ANTES de um projeto começar, para decidir o que cabe no escopo, quando for preciso mapear dependência entre as aplicações de um produto com vários perfis de usuário — tela com dependência cruzada, variação de exibição condicionada por configuração feita em outra aplicação, bloqueio de backend —, inclusive para decidir o escopo de uma modernização visual (facelift). NÃO use durante a implementação nem em auditoria de entrega já feita (use `auditoria-qa-interface`), nem para instrumentar evento de tracking (use `plano-tracking`).
---

# Mapeamento de dependências entre aplicações

Um produto costuma se dividir em várias aplicações, uma por perfil (ex.: cliente final, atendente, gestor, operação interna). Elas não são isoladas: uma tela de uma pode depender de dado ou configuração feita em outra. Esta skill torna essa dependência visível **antes** de decidir o escopo — tipicamente: o que entra num facelift sem esbarrar em lógica de backend ou em variação condicional não documentada.

## As três perguntas

Para cada tela/fluxo analisado:

1. **Dependência cruzada** — a tela depende de dado/config de outra aplicação? Qual aplicação, qual dado/config exatamente?
2. **Variação condicional** — a tela tem 2 ou 3 variações de exibição por causa de uma configuração feita por outro perfil? Quais são as variações e qual config dispara cada uma?
3. **Corte frontend/backend** — o que é puramente visual (front) e o que depende de lógica/regra de negócio (back)? Algo no back bloqueia um escopo "só front"?

Lente padrão da pergunta 3: **viabilidade de mudança só de front** — sinalizar todo bloqueio de back encontrado. Se for pedido o inverso ("o que no front depende desse back que vou mexer"), inverter só a forma de reportar; o levantamento é o mesmo.

Duas regras que não descem:

- **Nada de dependência inferida sem evidência** — cada uma aponta o arquivo, a tela ou o trecho de documentação que a sustenta.
- **Bloqueio de backend se declara**, nunca se estima por analogia com outra tela.

## Fonte de entrada

Funciona com documentação, com código ou com os dois, e roda mesmo sem acesso a repositório, declarando o que ficou por confirmar. Ordem de preferência:

1. **Só documentação** — quando a doc técnica for detalhada o suficiente. Mais rápido, não exige abrir código.
2. **Documentação + repositório** — doc primeiro para contexto; código só para confirmar ou completar o que a doc não cobre ou deixa ambíguo. Variação condicional raramente está documentada; costuma aparecer só no código (`if`, feature flag, leitura de config de outro serviço).
3. **Só repositório** — sem doc, ou doc desatualizada. Buscar direto os sinais de dependência cruzada.

## Processo

1. Ler a documentação (se houver) e listar as telas/fluxos da aplicação em escopo.
2. Para cada tela, checar as 3 perguntas contra a doc.
3. Marcar o que ficou sem resposta ou incerto.
4. Com repositório disponível, buscar (`grep`) sinais de dependência cruzada:
   - chamada a endpoint/serviço de outra aplicação;
   - leitura de flag/config que não é local (vem de outra aplicação);
   - branch condicional (`if`/`switch`) que renderiza variação de UI a partir desse dado externo.
5. Confirmar ou corrigir o que veio da doc com o que foi achado no código.
6. Montar o relatório marcando o que é **dado direto** (visto na doc ou no código) e o que é **inferência** (dedução sem confirmação) — nunca apresentar inferência como dado confirmado.

## Formato de saída

| Tela | Depende de outra aplicação? | Variação condicional? | Front / Back | Bloqueio de escopo (só front)? | Confiança |
|---|---|---|---|---|---|
| Nome da tela | Sim/Não — qual aplicação, qual dado | Sim/Não — quantas variações, qual config dispara | O que é front / o que é back | Sim/Não — o quê | Dado direto / inferência |

Fechar com um resumo: quantas telas têm dependência cruzada, quantas têm variação condicional, e a lista consolidada de bloqueios de backend que impedem um escopo "só front".

## Fronteira com outras skills

- `plano-tracking`: decide quais eventos instrumentar a partir de um fluxo — não analisa dependência entre aplicações nem faz corte front/back.
- `auditoria-qa-interface`: audita a fidelidade de uma entrega já implementada — roda depois, não decide escopo.
- `frontend-ui-engineering`: padrão de código a seguir ao implementar — esta skill roda antes, para decidir o que é viável.
