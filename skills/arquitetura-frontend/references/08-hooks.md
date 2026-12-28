# Hooks

Segundo desvio de nomenclatura da camada React: **spec de hook é camelCase**, casando com o hook
exportado, dentro de pasta kebab-case.

**Posição fractal.** Sob raiz compartilhada (opcionalmente por domínio — `hooks/checkout/use-parse-tags/`)
ou no `hooks/` de qualquer componente/página — forma idêntica em qualquer profundidade.

## Forma

```txt
use-<kebab-case-name>/
  index.ts(x)                # const useHookName = (params: Params) => ...  (.tsx só se retorna JSX)
  types.ts                   # Params + tipos locais — opcional
  schema.ts                  # schema zod que o hook valida — opcional
  <useHookName>.spec.ts(x)   # teste colocado, camelCase — opcional, nunca num __tests__/ raiz
  helpers/                   # funções puras para as quais o hook delega
    <kebab-name>.ts
```

## Regras

- **Pasta kebab-case com prefixo `use-`, entrada sempre `index.ts(x)`.** O prefixo mora no nome da
  pasta, para o hook crescer sem renomear arquivo para pasta. Hook nasce na pasta.
- **Pastas de agrupamento** (`hooks/checkout/`) são kebab-case, sem `use-` e sem barrel.
- **Spec em camelCase seguindo o hook exportado:** pasta `use-discard-tab/`, spec
  `useDiscardTab.spec.ts`.
- **Internos não triviais ganham `helpers/`**, como em componente.
- **Restrição do `get` vale aqui:** nada de `use-get-*` nem função `get*` no `helpers/` do hook.
  `use-customer-card-data/`, não `use-get-customer-card-data/`.

## Declaração e tipagem

- **Sempre `const`, nunca `function`** — hook não tem a exceção de lazy-load/default-export.

  ```ts
  const useSetupCustomerCardData = (params: Params) => { ... };
  ```

- **Tipo do argumento é `Params`, nunca `Props`.** `<HookName>Params` só sob as mesmas duas
  pressões de `<ComponentName>Props` (exportar; vários hooks no arquivo).
- **Mais de um argumento → campos em `Params`.**

## Manipuladores de evento

Mesma separação de componentes: funções que o hook **declara** são `handle<EventName>`; callbacks
que **recebe** via `Params` são `on<EventTrigger>`. Quem consome declara o próprio `handle*` sem
colisão.

```ts
const useDiscardTab = ({ onDiscard }: Params) => {
  const handleDiscard = (tabId: string) => {
    resetTabState(tabId);
    onDiscard(tabId);
  };
  return { handleDiscard };
};
```
