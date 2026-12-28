---
name: auditoria-qa-interface
description: >-
  Use antes de aprovar ou reprovar a entrega de tela ou componente de UI já implementado, haja ou
  não história e critério de aceite, e em qualquer redesign de tela existente; quando perguntarem
  se a tela bate com o Figma, se o componente do design system foi usado como projetado, ou se a
  entrega cobre os critérios de aceite e o fluxo mapeado. NÃO use para auditoria de lógica de
  backend/API pura, sem componente visual, nem para revisão de design ainda não implementado
  (design-critique/design-handoff).
---

# Auditoria de QA — Figma, código e critério de aceite

Três references, nesta ordem de prioridade quando aplicável:

| Arquivo | Quando usar |
|---|---|
| `references/sem-criterio-definido.md` | **Primeiro**, sempre que não houver história/critério de aceite pronto para a tarefa |
| `references/fidelidade-visual.md` | Comparação pixel-perfect Figma vs código renderizado — zero desvio tolerado, salvo divergência esperada de migração de token |
| `references/checklist-componente.md` | Confirma que o componente do design system foi usado como projetado, não só "parece certo" |

## Ordem de auditoria completa

1. Existe história/critério de aceite para esta tarefa?
   - Não → seguir `references/sem-criterio-definido.md` antes de continuar.
   - Sim → prosseguir.
2. Existe fluxo mapeado (ex.: sitemap/FigJam) para esta tela/feature? O implementado bate com o
   fluxo (todos os estados/exceções cobertos, nenhum caminho sem saída)?
3. Auditar fidelidade visual: `references/fidelidade-visual.md`. **Zero desvio tolerado** —
   qualquer diferença de px, cor, tipografia ou estado é reprovação, listada individualmente.
   Única exceção: divergência esperada de migração de token (passo 4 da reference).
4. Auditar uso correto de componente: `references/checklist-componente.md`.
5. Conferir os critérios de aceite da história (documento de requisitos do projeto, se existir),
   um a um, como itens testáveis — não como impressão geral.

## Ferramentas necessárias

Acesso ao Figma (ex.: `get_design_context` do Figma MCP) para puxar a spec exata do frame, e
navegador com screenshot e inspeção de DOM (`getComputedStyle`) para conferir o código
renderizado. Sem essas duas capacidades, a fidelidade visual não pode ser auditada com o rigor
exigido — sinalizar a limitação em vez de aprovar por inspeção visual solta.

## Formato de veredito

Aprovado / Reprovado, com lista objetiva de divergências quando reprovado — cada item aponta: o
que está, o que deveria ser (segundo Figma/critério/fluxo) e a fonte que embasa (frame Figma,
critério de aceite ou fluxo mapeado). Divergências esperadas de migração e lacunas sinalizadas
vão em lista própria, sem reprovar. Nunca resumir divergências como "pequenos ajustes" — cada
uma é um item de reprovação próprio.
