# Auditoria de fidelidade visual — Figma vs código

Confere se a implementação bate exatamente com o frame aprovado no Figma. Critério: **zero desvio
tolerado**. Qualquer diferença de dimensão, cor, espaçamento, tipografia ou estado de componente é
reprovação — não existe "ficou próximo o suficiente". Única exceção: migração de token (passo 4).

## Passo a passo

1. **Puxar a spec do Figma** do frame aprovado (arquivo do design system ou o de handoff
   específico, conforme o caso; se não estiver claro qual vale, perguntar). Extrair: dimensões
   exatas, tokens de cor aplicados, tipografia (fonte/peso/tamanho/line-height), espaçamento
   (padding, gap, margin), variantes/estados do componente.
2. **Renderizar o código real** — rodar a aplicação e tirar screenshot da tela no mesmo
   breakpoint/viewport do frame comparado.
3. **Comparar elemento por elemento:**
   - Dimensão (largura, altura, padding, gap) — em px, sem arredondar a favor do código.
   - Cor — nunca "parece igual"; confirmar via `getComputedStyle` que o valor RGB resolvido bate
     com o token esperado (motivo em `references/checklist-componente.md`).
   - Tipografia — fonte, peso, tamanho, line-height exatos.
   - Estado (default/hover/disabled/erro) — se o Figma especifica um estado, o código implementa
     esse estado exato, não uma aproximação genérica.
4. **Qualquer divergência = reprovação**, mesmo sutil (1px de padding, tom de cinza levemente
   diferente, peso de fonte trocado). Listar cada uma individualmente. **Única exceção, a migração
   de token:** valor de token (cor, espaçamento, raio, largura de borda, sombra, tamanho de ícone)
   que mudou no Figma e ainda não migrou no código, quando a migração está registrada como
   pendente pelo design system do projeto, sai como **divergência esperada de migração**, listada
   com o token e os dois valores, e não reprova. Reprova se o código usa o token errado ou um valor
   solto. Token novo ainda sem classe na biblioteca sai como lacuna sinalizada, não como
   reprovação.
5. Se Figma e código coincidirem em todos os pontos (descontada a divergência esperada do passo
   4), aprovar essa dimensão e seguir para os critérios de negócio (`SKILL.md`, "Ordem de
   auditoria completa").

## Ferramentas

- Figma (ex.: `get_design_context`) — spec exata do frame (dimensões, tokens, variantes).
- Navegador (screenshot + `getComputedStyle`) — estado real do código rodando.
- Nunca aprovar por comparação puramente visual de screenshot sem conferir o valor computado — um
  fundo transparente sobre outro fundo claro pode *parecer* certo por coincidência sem ser o token
  correto.
