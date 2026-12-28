# Auditoria de uso correto de componente

Verifica se o componente da biblioteca de componentes do projeto foi usado como foi projetado — não
só se "parece certo" na tela.

## O que checar

1. **Componente certo para o contexto certo.** Componentes com layout/tamanho fixo servem a um uso
   específico, não a qualquer situação que "parece" com o nome. Ex.: sub-componentes de cabeçalho
   de painel (título e subtítulo pequenos, ambos semibold) forçados numa tela de login com título
   grande e subtítulo regular dão resultado errado mesmo com intenção correta. O certo ali é HTML
   semântico (`header`, `h1`, `p`) com as classes de token da biblioteca.
2. **Nenhum sistema de token paralelo.** Reprovar se o código define token/CSS próprio (ex.: um
   `tokens.css` redefinindo cor) em vez de usar o que a biblioteca expõe. Conferir o nome exato da
   variável/classe no pacote instalado (CSS compilado e `.d.ts` em `node_modules`), não confiar no
   nome como aparece no Figma.
3. **Cor via classe compilada, não variável CSS crua.** Se a biblioteca guarda nas variáveis só os
   canais RGB (ex.: `--background-surface: 255 255 255`), usar `var(--x)` direto gera CSS inválido,
   ignorado em silêncio, sem erro de build. Reprovar `var(--token)` fora de `rgb()` nesse caso e
   preferir a classe utilitária já compilada a reconstruir a cor à mão.
4. **A classe existe de fato no CSS compilado.** Nem toda combinação teórica da escala existe na
   versão instalada — confirmar no CSS compilado antes de aprovar. Se não existir, o código deveria
   usar o utilitário normal do projeto (ex.: Tailwind) em vez de uma classe que não resolve.
5. **`@import` do CSS da biblioteca antes de qualquer outra regra.** Reprovar se vier depois de
   `@tailwind base/components/utilities` ou de outra regra — o import é descartado em silêncio.
6. **Sem espaçamento duplicado.** Componente com margem própria (ex.: um divisor com margem
   vertical) somado ao `gap` do container pai dobra o espaçamento. Conferir `getComputedStyle`
   antes de aceitar espaçamento maior que o esperado como "diferença de design".

## Onde procurar

Na dúvida sobre comportamento real, ler o código-fonte do componente dentro de `node_modules`, em
vez de assumir pelo nome ou pela documentação (ex.: Storybook), que pode estar desatualizada em
relação ao pacote instalado.
