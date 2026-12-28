# Adapter: React Router (app web React com roteamento manual)

**Camadas:** núcleo + React. Vincula as duas ao roteamento manual (react-router ou qualquer roteador
em que o app é dono da tabela de rotas). Traço definidor: **roteamento é um módulo, não convenção
de framework** — `router/` possui todo o assunto de roteamento; `pages/` possui só componentes.

## Aliasing de caminho

Troque imports relativos profundos por alias de raiz (`~/*` → `src/*`). Com bundler que não lê os
paths do tsconfig em build (Vite, webpack), declare duas vezes — `compilerOptions.paths` e o alias
do bundler — ou use plugin-ponte (`vite-tsconfig-paths`). Test runner que passa pela config do
bundler herda o alias.

## O módulo `router/`

Módulo padrão (uma entrada, internos fractais). Os nomes são ilustrativos; o exigido é a
*separação de responsabilidades*:

```txt
src/router/
  index.tsx            # componente Router — monta a partir das tabelas, conecta layouts + guards
  types.ts             # tipo da declaração de rota (path, component, layout, meta, …)
  consts/
    routes-paths.ts    # objeto as-const de paths; rotas com parâmetro como funções construtoras
                       #   ROUTES.ORDER_DETAILS: (id) => `/orders/${id}`
    routes-groups.ts   # tabelas de declaração por grupo de acesso
                       #   path → lazy(() => import('~/pages/...'))
  components/          # guards/wrappers (auth guard, redirect…)
    <GuardName>/
  hooks/               # hooks do módulo (transições, redirects…)
    use-<name>/
```

Quatro separações a preservar:

- **Paths e declarações são dois assuntos, dois arquivos.** Paths: fonte única de strings de URL,
  objeto `as const` com construtoras para parâmetro. Declarações: mapeiam paths para imports lazy
  de página, agrupadas por nível de acesso, tipadas pelo tipo de declaração do módulo.
- **Navegação sempre pelo objeto de paths** — `navigate(ROUTES.ORDER_DETAILS(id))`, nunca literal
  de string na página, nunca segunda cópia das consts.
- **Guards são componentes do módulo do router**, em `router/components/` — não em `components/`
  compartilhado nem em páginas.
- **Páginas entram só como `lazy(() => import(...))`** nas tabelas; página nunca registra a própria
  rota.

## A árvore `pages/` — só componentes

```txt
src/pages/
  (auth)/                    # parênteses: organização pura, sem significado de URL
    Login/
  <area>/                    # kebab-case: segmento de URL, sem componente
    Orders/                  # PascalCase: página real — URL e componente
      [id]/                  # parâmetro dinâmico
      OrderDetails/          # sub-página: <Singular><Ação> sob o pai plural
      OrderCreate/
      events/                # segmento kebab mais fundo: só URL
        Create/              # página montada nessa URL
  StandalonePage/            # página de raiz fora de área
```

- **O casing sob `pages/` diz o que a pasta contribui:**
  - `(parênteses)/` — só organização, nunca aparece na URL;
  - `kebab-case/` — segmento de URL **sem componente**, em qualquer profundidade;
  - `PascalCase/` — página de fato: URL **e** componente;
  - `[colchetes]/` — parâmetro dinâmico.
  Misturar os quatro só funciona porque cada casing tem significado — não os borre.
- **Pasta de página tem a forma exata de componente** (PascalCase, `index.tsx`, `components/`,
  `hooks/`, `contexts/`, `types.ts` locais). Página é só um componente que o router monta.
- **Sub-páginas de coleção seguem `<Plural>/<Singular+Ação>`:** `Orders/OrderDetails/`,
  `Orders/OrderCreate/`.
- A árvore espelha frouxamente as URLs, mas quem decide a URL é a tabela de declaração; a pasta só
  organiza código.
