# Modo Complementares — breakpoints

**Pré-requisito**: a tela-fonte é sempre a **BASE** do conjunto (view/tela principal, no esquema BASE/VAR/FEEDBACK/BP) — já existente no Figma, com instâncias reais de componente do DS.

## Passo 0 — qual tipo de conteúdo

Breakpoint segue a regra do **tipo de conteúdo da BASE**, não uma regra única (ex.: tela-tabela, tela-painéis). Não estando óbvio o tipo, **perguntar antes de gerar**. As regras de cada tipo — largura máxima, borda, reflow, menu e barra superior — são da documentação de layout do DS, dona única; esta página só diz quais frames gerar. Tipo sem regra documentada: lacuna, perguntar.

**Mobile-first sem padrão definido é lacuna, não regra a inferir.** Pedido mobile-first sem convenção no projeto: parar e declarar a lacuna em vez de aplicar a regra desktop-first por analogia.

## Os frames de construção (desktop-first)

A tela base é desenhada em largura desktop (ex.: 1440×1024); **o frame de breakpoint varia só a largura**. Valores e faixas dos breakpoints vêm dos tokens do DS (dono único); a tabela abaixo é o padrão de referência, com escala no estilo Tailwind mais um `xs` personalizado. Ajuste às larguras do projeto mantendo a estrutura: uma referência máxima, um frame por breakpoint adotado, uma referência mínima. Pedido que nomeia os frames gera exatamente esses. Fora disso e dos casos abaixo, não perguntar quantidade.

| # | Frame | Largura | O que é |
|---|---|---|---|
| 1 | referência máxima | 1920px | **não é breakpoint** — extremo de construção |
| 2 | menor do XL | 1280px | breakpoint `xl` |
| 3 | menor do LG | 1024px | breakpoint `lg` |
| 4 | menor do MD | 768px | breakpoint `md` |
| 5 | menor do SM | 640px | breakpoint `sm` |
| 6 | menor do XS | 480px | breakpoint `xs` (personalizado) |
| 7 | referência mínima | 360px | **não é breakpoint** — estado base, extremo de construção |

Cada breakpoint gera um frame na base da faixa — a largura em que ela está prestes a quebrar. As referências de extremo conferem se o conteúdo fica legível e harmônico nos dois limites: a **máxima** entra quando a tela tem faixa desktop (tela só-mobile não a leva, e segue como lacuna); a **mínima**, quando a tela tem faixa mobile.

### Tela que só existe em desktop

Quando a tela tem **desenho mobile próprio** — outra tela, não a mesma reduzida —, a versão desktop **não gera SM, XS nem REF MIN**: ficam REF MAX, XL, LG e MD, sendo o MD o piso do desktop. Abaixo disso, constrói-se na tela mobile, com a convenção dela. Breakpoint extra pedido explicitamente entra aqui também.

### Breakpoint existente no código e fora do padrão

Breakpoint que o framework oferece mas o projeto não adota (ex.: `2xl` 1536px do Tailwind) **só é gerado sob pedido explícito**. Não citado, **pular** — e não perguntar: a ausência já é a resposta. Sem ele, o salto é do XL direto para a referência máxima: entre as duas a tela **só estica**; em layout com conteúdo central travado, quem cresce são as bordas laterais.

## O que gerar, por execução

1. Confirmar o tipo de conteúdo da BASE (Passo 0) e o sistema da tela.
2. Para cada frame que vale neste pedido, duplicar a BASE (light mode) e redimensionar para a largura do frame, ajustando o reflow conforme a documentação de layout (borda externa, variante da barra superior e estado do menu da faixa, empilhar painéis, tabela rolando dentro do container) — não é só encolher o frame. Valor por faixa não decidido na documentação: sinalizar antes de gerar, não presumir.
3. Confirmar antes de finalizar: todos os frames usam variáveis do DS (não hex/px soltos)? Se não, corrigir antes de entregar.

## Nomenclatura das faixas (usar exatamente estes textos)

- `REF MAX - 1920`
- `XL - 1280`
- `LG - 1024`
- `MD - 768`
- `SM - 640`
- `XS - 480`
- `REF MIN - 360`

Breakpoint extra pedido explicitamente segue o mesmo padrão (ex.: `2XL - 1536`). O **formato visual** do rótulo é da etapa de organização do board — aqui valem só os valores.

## Ambiguidade de reflow

Elemento cujo comportamento num breakpoint não está óbvio (o que esconde, o que empilha, o que muda de padding além do que a documentação cobre): não presumir — perguntar.
