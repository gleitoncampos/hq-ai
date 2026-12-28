# Modo geração/atualização: os 10 passos

1. Confirmar os requisitos com a especificação do projeto, se existir, ou perguntar a quem pediu o
   fluxo. Determinar se é sitemap (visão geral) ou fluxo detalhado (jornada específica).
2. Usar forma e cor de `references/legenda.md` à risca. Distinguir cor de papel (herdada, varia
   por quem executa o passo) de cor fixa (erro, aviso, feature, banco de dados, nota). Precisando
   de forma ainda não usada, conferir o enum de `shapeType` antes de improvisar.
3. Nomear no padrão: "Tela: [nome]", "Modal: [nome]", "ERRO #NN - [descrição]", pergunta objetiva
   de sim/não para condicionais e para `DIAMOND`, ou pergunta aberta quando o `DIAMOND` abre em 3+
   desfechos, com toda saída rotulada (legenda, "Conectores").
4. Antes de criar erro novo, procurar no board erro equivalente já numerado e reaproveitar o
   número.
5. Agrupar em `frame` todo conjunto de passos que represente uma tela com múltiplos
   sub-estados/ações internas.
6. Gerar/atualizar sempre via `use_figma` (guidance `skill://figma/figma-use/SKILL.md` carregada
   antes), com `figma.createShapeWithText()` e `shapeType` explícito. Não usar `generate_diagram`,
   nem em rascunho.
7. Nunca deixar caminho sem saída: todo nó final leva a "FINAL DO FLUXO" ou retorna a ponto já
   mapeado.
   7.1. Antes de escrever o texto de cada nó, checar se cabe na forma; longo, quebrar linha (`\n`)
   ou resumir e mover o detalhe para nota anexa. Nunca deixar para ajustar depois.
8. Aplicar o "Layout" da legenda: espaçamento mínimo, uma coluna por ramo, conector nunca
   atravessando nó/texto de terceiros, sem conector órfão. Ao atualizar, apagar os conectores que
   a nova rota substitui.
9. Aplicar os padrões de modelagem da legenda: (a) saída para múltiplos destinos = uma forma por
   destino; (b) tela com conteúdo variável = conteúdo-base na `SQUARE`, uma `PREDEFINED_PROCESS`
   por variação; (c) erro inline = `OCTAGON` de feedback genérico, sem número; (d) erro que navega
   = `SQUARE` variante de erro em `Light Red`; (e) mesma função com 2+ checagens = mesmo título de
   nó repetido.
10. **Gate final, obrigatório:** screenshot (`get_screenshot`/`get_figjam`) e revisão visual,
    sozinho ou via skill invocada, antes de reportar como concluído. Um humano precisa ler o fluxo
    de cara. Achou forma sobreposta ou texto vazando? Corrigir e tirar novo screenshot.
