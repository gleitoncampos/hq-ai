# Estrutura da Visão de Handoff Detalhado

Serve para quem vai trabalhar tela por tela depois (ex.: quem for redesenhar). Prioriza contexto
completo por tela: todas as variações, todos os estados de erro/feedback, tudo visível junto.

Hierarquia (adapte o que existir, pule o que não existir):

- **Nível de agrupamento superior** (opcional — só existe se o sistema tiver uma unidade de
  agrupamento acima da tela individual; pode se chamar "conjunto", "módulo", "seção", "fluxo", ou
  simplesmente não existir se o material for pequeno/plano). Um cabeçalho por grupo, full-width,
  com o nome/código desse grupo.
- **Nível de tela/estado** (sempre existe, é o núcleo da estrutura): um cabeçalho por tela
  específica, com o nome em linguagem humana (regra de nomenclatura no `SKILL.md`).
- **Categorização dentro da tela** — três categorias possíveis:
  - **Base**: a versão mais simples/representativa do estado (o "estado padrão" de quem olha a
    tela pela primeira vez).
  - **Variação**: mudanças de conteúdo/configuração que não mudam o propósito da tela (ex.:
    mesma tela com dado diferente, plataforma diferente, quantidade diferente de itens).
  - **Feedback/estado especial**: resultado de uma ação, erro, confirmação, sucesso — um estado
    que só aparece em resposta a algo, não é o estado inicial.
  - Cabeçalho de categoria só existe se a categoria tiver conteúdo naquela tela (regra de ouro
    no `SKILL.md`).
