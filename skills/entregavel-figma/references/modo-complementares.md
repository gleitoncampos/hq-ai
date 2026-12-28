# Modo Complementares — dark mode

**Pré-requisito**: a tela-fonte é sempre a **BASE** do conjunto (view/tela principal, no esquema BASE/VAR/FEEDBACK/BP) — já existente no Figma, com instâncias reais de componente do DS.

O que gerar, por execução (= uma tarefa/handoff):
1. Localizar a BASE no canvas — perguntar qual frame usar se não estiver óbvio pelo contexto.
2. Duplicar a BASE e trocar a variável de modo (light→dark) na cópia — não recriar do zero.
3. Confirmar antes de finalizar: o frame de dark mode usa variáveis do DS (não hex/px soltos)? Se não, corrigir antes de entregar. Refazer a checagem de contraste no modo dark.

Breakpoint de tela que já existe é procedimento separado: `references/breakpoints.md`.
