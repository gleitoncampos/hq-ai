# Checklist antes de finalizar

Cada item sai marcado **[dura]** ou **[recomendada]**. O efeito de cada marca, e do item sem marca,
está no `SKILL.md`, seção "Duas classes de regra".

- [ ] **[dura]** Todo passo, decisão e exceção do escopo acordado está no fluxo?
- [ ] **[dura]** Gerado ou atualizado por `use_figma` com `shapeType` explícito, nunca por
      `generate_diagram`, nem em rascunho?
- [ ] **[dura]** Forma certa para o **tipo** do nó, nenhuma inventada: tela, modal, decisão, passo
      de sistema e exceção não se trocam (Modal é `SPEECH_BUBBLE`, não `DIAMOND`; passo de sistema
      não é a `SQUARE` de tela), e toda forma está no enum de `shapeType` de
      `references/legenda.md`? Adotar forma do enum ainda não usada é permitido.
- [ ] **[recomendada]** Dentro do mesmo tipo, a variante certa (`SHIELD` técnico ×
      `PARALLELOGRAM_RIGHT` de configuração)?
- [ ] **[dura]** Cor de papel aplicada conforme o dono do passo (tabela de papéis do projeto), e
      cor fixa mantida nos que não herdam (erro, aviso, feature, banco de dados, nota)?
- [ ] **[recomendada]** **Preset certo, não só o matiz**: cores de papel na variante `Light` (salvo
      o papel de destaque, forte de propósito); `OCTAGON` em `Light Red`/`Light Yellow`, nunca
      `Red`/`Yellow` lisos?
- [ ] **[dura]** **Texto legível sobre o fundo atual** (escuro sobre Light/White/Green/Gray, branco
      só sobre Black), inclusive em nó herdado de cópia que pode carregar texto branco antigo?
- [ ] **[dura]** Erros numerados, reaproveitando número existente quando aplicável?
- [ ] **[dura]** Nenhum caminho termina sem saída?
- [ ] **[recomendada]** Frame usado para sub-fluxo coeso, quando aplicável?
- [ ] **[dura]** Toda saída de decisão, binária ou de 3+ desfechos, tem rótulo com o desfecho certo
      do ramo? Texto no conector explicando a regra de negócio quando a transição não é óbvia pelo
      nome dos nós?
- [ ] **[dura]** Nenhum conector órfão de versão anterior, nenhuma forma sobreposta, nenhum
      conector atravessando nó ou texto de terceiros?
- [ ] **[recomendada]** Espaçamento mínimo respeitado e nenhum label de conector encostando em
      outro **sem prejuízo de leitura**. Encostou a ponto de não se saber qual rótulo é de qual
      conector, cai no item `[dura]` do print.
- [ ] **[dura]** **Nenhum texto vaza ou invade a forma vizinha**: quebrado em `\n` ou resumido com
      detalhe em nota anexa, e nenhuma forma se sobrepôs para caber texto?
- [ ] **[dura]** **Print de conferência tirado e revisado** (não só planejado) antes de reportar
      concluído: um humano lê o fluxo de cara?
- [ ] **[recomendada]** Frame geral (moldura externa) sem cor de fundo?
- [ ] **[recomendada]** Direção horizontal (eixo principal esquerda→direita, ramos abrindo
      verticalmente), salvo exceção explícita?
- [ ] **[dura]** Saída para múltiplos fluxos de destino usa uma forma por destino?
- [ ] **[dura]** Tela com conteúdo variável tem **cada variação documentada**, não escondida no
      texto da `SQUARE`?
- [ ] **[recomendada]** Cada variação numa `PREDEFINED_PROCESS` própria, separada do
      conteúdo-base?
- [ ] **[dura]** Erro inline (mesma tela) como `OCTAGON` de feedback genérico (sem número), e erro
      que navega para tela nova como `SQUARE` variante em `Light Red`?
- [ ] **[recomendada]** Grid fixo (~400px X / ~250px Y de passo, a folga vencendo a cadência quando
      colidem) e tamanho de forma pela tabela de referência por tipo?
- [ ] **[recomendada]** Faixa Y do caminho feliz não se deslocou, e cada ramo abriu no lado certo
      (sistema/disponibilidade acima; dado/validação abaixo)?
- [ ] **[dura]** Nó de início carrega **título e subtítulo**, e o subtítulo nomeia o **gatilho
      real** em linguagem do usuário?
- [ ] **[recomendada]** Rótulo de conjunto usa `CHEVRON` teal inline no conector (nunca `TEXT`
      solto), e o nó de início está na escala ~2×, título e subtítulo empilhados e centralizados,
      subtítulo entre aspas?
- [ ] **[recomendada]** Nome de nó de tela na convenção certa: `View: [nome] (enum X)` no caminho
      feliz, `Tela: [nome] — variante de erro` na exceção, sem misturar para o mesmo tipo de nó?
- [ ] **[recomendada]** Mesma função com 2+ checagens em sequência modelada com o **mesmo título
      de nó** repetido, não como fluxos separados?
- [ ] **[recomendada]** `OCTAGON` de feedback na mesma coluna da decisão que o originou?
- [ ] **[recomendada]** Saída para link externo reaproveita a `ELLIPSE` branca de continuação
      ("REDIRECIONAMENTO: Link externo"), sem forma nova?
- [ ] **[recomendada]** Loop de retorno global usa conector tracejado colorido, roteado por fora da
      moldura principal?
- [ ] **[recomendada]** Conector saindo de condicional binária colorido por desfecho (verde no
      positivo, vermelho no negativo), não tudo cinza?
