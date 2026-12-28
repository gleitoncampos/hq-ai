# Modo Base — tela ou componente novo, ou redesenho

Fluxo obrigatório:
1. Se útil como referência visual, use `generate_figma_design` para capturar a UI/protótipo com precisão de layout em pixel — isso é **só referência**, nunca o entregável.
2. Use `use_figma` (com a guidance `skill://figma/figma-use/SKILL.md` carregada antes) para montar o resultado real, com instâncias de componente do arquivo do DS (`SKILL.md`, seção "Fonte de verdade"), variáveis aplicadas (cor, tipografia, espaçamento conforme os tokens do sistema da tela) e propriedades/variantes corretas.
3. Ajuste o output do passo 2 para bater com a referência visual do passo 1 (espaçamento, dimensões, tratamento visual).
4. Se a captura de referência tiver imagens, transfira os fills de imagem para o output final antes de descartar a referência.
5. Delete a captura de referência do passo 1 — ela não pode permanecer no arquivo entregue.
6. Confirme antes de finalizar: o resultado usa instâncias reais (não frames soltos)? As variáveis de cor/tipografia estão vinculadas (não hardcoded)? Qualquer "não": corrija antes de entregar.

**Container aninhado**: o Figma não permite aninhar uma instância de um componente dentro de si mesma. Se o DS tem um container genérico (ex.: "Panel") e você precisa de um dentro de outro, use a variante irmã própria para isso (ex.: "Inner-Panel"); não existindo, pergunte. O conteúdo interno do container varia caso a caso: não force um componente fechado além da casca (header + divisória + área de conteúdo).
