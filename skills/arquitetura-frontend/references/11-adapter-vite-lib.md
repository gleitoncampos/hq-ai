# Adapter: Vite library mode (pacote publicado)

**Camadas:** núcleo, + React se a biblioteca distribuir componentes/hooks. Aqui a regra do barrel
único passa de convenção a **garantia por ferramenta**: a fronteira do pacote *é* a fronteira do
módulo.

## Entradas declaradas na raiz; o código se divide livremente por dentro

Os pontos de entrada públicos são declarados uma vez (`package.json` `exports` + entradas de build
do Vite). Tudo sob `src/` segue o fractal, sem relação com o número de entradas — uma entrada é só
um barrel sobre unidades internas.

- **Entrada única (padrão):**

  ```jsonc
  {
    "exports": {
      ".": { "types": "./dist/index.d.ts", "import": "./dist/index.js" }
    }
  }
  ```

- **Múltiplas entradas** — quando o consumidor precisa puxar uma fatia sem o resto (`./utils`,
  `./components`, `./hooks`). Caso motivador: consumidor SSR/RSC importando utils puros sem arrastar
  componente client-only (APIs de navegador, fronteira `'use client'`):

  ```jsonc
  {
    "exports": {
      ".": { "types": "./dist/index.d.ts", "import": "./dist/index.js" },
      "./utils": { "types": "./dist/utils.d.ts", "import": "./dist/utils.js" },
      "./components": { "types": "./dist/components.d.ts", "import": "./dist/components.js" },
      "./hooks": { "types": "./dist/hooks.d.ts", "import": "./dist/hooks.js" }
    }
  }
  ```

  Divida pela fronteira de consumo (o que se importa junto com segurança), não por tipo de arquivo.

O mapa `exports` impede fisicamente deep-import de internos — a forma mais forte da regra do barrel.

## Layout

```txt
src/
  index.ts          # barrel raiz — entrada "."
  utils/index.ts    # barrel de "./utils" (só se a entrada existir)
  components/index.ts
  hooks/index.ts
  <unit>/           # unidades internas, alcançáveis só pela entrada que as reexporta
```

## Build

- `vite.config.ts` → `build.lib.entry` como objeto, uma chave por entrada
  (`{ index: 'src/index.ts', utils: 'src/utils/index.ts', ... }`), sincronizado com `exports`.
- Externalize o que o consumidor fornece: `build.rollupOptions.external` (`react`, `react-dom`, …)
  espelhado em `peerDependencies`.
- Emita tipos (`vite-plugin-dts` ou `tsc --emitDeclarationOnly`) para a condição `types` resolver.

## Notas

- Alias interno (`~/*`) é aceitável no desenvolvimento, mas não pode vazar para os `.d.ts` —
  configure o build de tipos para resolvê-lo.
- `libs/` é raro em biblioteca publicada: em geral ela aceita clientes já configurados por quem
  consome, em vez de inicializar os próprios.
- Specs seguem a mesma colocação e são excluídas do build, não movidas.
