---
name: fluxos-figjam
description: Use quando a tarefa envolver mapear jornada, criar ou atualizar sitemap, ler e interpretar um fluxo que já existe no FigJam, ou desenhar um fluxo novo de decisão e exceção no FigJam. NÃO use para desenhar a tela ou o componente em si (é a `entregavel-figma`), para token, cor, espaçamento e estado de interface do design system, nem para diagrama genérico fora de FigJam.
---

# Fluxos e sitemaps no FigJam

## Lembrete fixo

O fluxo existe para ser **lido por um humano**. Forma sobreposta a outra, ou texto vazando para a
forma vizinha, torna o fluxo inutilizável mesmo com a lógica certa. Nunca deixar texto correr para
fora da forma: quebrar linha (`\n`) nos pontos que ajudam a leitura, ou resumir e mover o detalhe
para uma nota anexa.

**Gate obrigatório:** ao terminar qualquer fluxo, novo ou atualização, tirar screenshot
(`get_screenshot`/`get_figjam` do servidor MCP do Figma) e **revisar visualmente** antes de
reportar como concluído. Forma sobreposta ou texto vazando? Corrigir e tirar novo print. Reportar
sem esse print não é aceitável. Detalhe em `references/legenda.md`, seção "Layout".

## Duas classes de regra: dura e recomendada

Cada item de `references/checklist-final.md` sai marcado **[dura]** ou **[recomendada]**, e a marca
é a régua:

- **Dura, reprova.** O que muda o que o fluxo *diz*: passo, decisão ou exceção faltando; caminho
  sem saída; saída de decisão sem rótulo ou com rótulo errado; cor de significado fixo trocada
  (erro, aviso, feature, banco, nota) ou papel errado atribuído a um passo; número de erro
  duplicado ou não reaproveitado; forma que troca o **tipo** do nó (tela, modal, decisão, passo de
  sistema, exceção), inclusive erro inline × erro que navega, ou forma fora do enum de `shapeType`;
  destinos de saída empilhados numa forma só. O que torna o fluxo ilegível: forma sobreposta, texto
  vazando, texto sem contraste, conector atravessando nó ou texto de terceiros. E o que tira a
  garantia de vocabulário e conferência: geração fora de `use_figma`, print de conferência não
  tirado e revisado.
- **Recomendada, observação.** Acabamento visual: medida, folga, passo de grid, tamanho de forma,
  variante de forma dentro do mesmo tipo, prefixo de nome, variante de preset (`Light` × forte),
  posição e direção.

Desvio de item recomendado entra no veredito como observação e a entrega segue. **Item sem marca
conta como dura.** Regra que não é item do checklist pesa pela marca do item que a cobre; sem item
que a cubra, o desvio vira observação. Quem confere lê a marca, não classifica na hora. Regra que
precise reprovar ganha item próprio no checklist.

## Onde está cada coisa

| Arquivo | Escopo |
|---|---|
| `references/legenda.md` | Forma, cor, layout, conectores e nomenclatura: a gramática de todo fluxo/sitemap |
| `references/exemplo-anotado.md` | Exemplo anotado: cascata de erro, frame de sub-fluxo, condicional de configuração × técnica |
| `references/modo-leitura.md` | Ler e interpretar um fluxo existente |
| `references/modo-geracao.md` | Gerar ou atualizar, em 10 passos |
| `references/checklist-final.md` | Conferência antes de finalizar |

`legenda.md` e `exemplo-anotado.md` andam juntas.

## Board de referência do projeto

Antes de gerar, perguntar se o projeto tem um board FigJam de referência (fileKey + node da
legenda e dos sitemaps existentes). Havendo, ler a legenda dele e conferir se segue esta convenção.
Não seguindo, sinalizar a divergência em vez de misturar dois padrões visuais no mesmo board.
Também confirmar a **tabela de papéis** do projeto (quem é cada cor de papel; ver legenda).

## Dois modos

- **Leitura/interpretação:** `references/modo-leitura.md`.
- **Geração/atualização:** `references/modo-geracao.md`, os 10 passos, à risca.

## Inegociáveis dos dois modos

- **Ferramenta:** gerar/atualizar sempre por `use_figma` (com a guidance
  `skill://figma/figma-use/SKILL.md` carregada antes), com `figma.createShapeWithText()` e
  `shapeType` **explícito**: é o único caminho que garante o vocabulário, inclusive as formas sem
  equivalente em Mermaid (`SHIELD`, `OCTAGON`, `INTERNAL_STORAGE`, `SPEECH_BUBBLE`, `CHEVRON`).
  **Nunca `generate_diagram`, nem em rascunho**: ele renderiza estilo Mermaid, não nós nativos
  `SHAPE_WITH_TEXT`.
- **Nunca caminho sem saída:** todo nó final leva a um "FINAL DO FLUXO" explícito ou retorna a um
  ponto já mapeado.
- **Forma ainda não usada:** conferir o enum de `shapeType` em `references/legenda.md` antes de
  improvisar.
- **Antes de encerrar:** rodar `references/checklist-final.md` e o gate do print.
