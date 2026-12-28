# Componentes

Primeiro desvio de nomenclatura da camada React: **pasta PascalCase significa "renderiza JSX".**

**Posição fractal.** Sob raiz compartilhada agrupada por domínio (`components/checkout/CustomerCard/`),
dentro do `components/` de uma página ou aninhado no `components/` de outro componente — a forma é
idêntica em qualquer profundidade.

## Forma

```txt
<PascalCaseComponentName>/
  index.tsx                  # const ComponentName: FC<Props> = ...
  types.ts                   # Props + tipos locais — opcional, pode ficar inline
  schema.ts                  # schema zod do form/input deste componente — opcional
  styles.ts | <kebab>.scss   # estilo — opcional
  <ComponentName>.spec.tsx   # teste colocado — opcional, nunca num __tests__/ raiz
  utils.ts                   # helpers pequenos só deste componente — opcional
  helpers/                   # funções puras quando utils.ts ficaria apertado
    <kebab-name>.ts
  hooks/                     # hooks só deste componente
    use-<name>/              # forma de hook — 08-hooks.md
  components/                # filhos, mesma forma, recursivamente
    <ChildName>/
```

## Regras

- **Pasta PascalCase, entrada sempre `index.tsx`** — nunca `ComponentName.tsx` solto. Componente
  nasce na pasta.
- **Pastas de agrupamento são kebab-case** (`components/checkout/`, `components/modals/`) — não são
  componentes.
- **Aninhamento ilimitado**; filho segue a mesma forma, nunca "mais simples".
- **Estilo colocado** (`styles.ts` ou `<kebab-name>.scss`), nunca em pasta global salvo se
  genuinamente entre-componentes.
- **Validação de form colocada em `schema.ts`**, singular; o tipo pode ser `z.infer`
  (ver `04-consts-e-types.md`).

## Declaração e tipagem

- **Padrão `const` + `FC`:**

  ```tsx
  const CustomerCard: FC<Props> = ({ customer, onSelect }) => { ... };
  ```

- **`function ComponentName()` só quando o framework exige função nomeada em `export default`** —
  rota lazy-loaded, `page.tsx`/`layout.tsx` de Next.js. Fora isso, nunca.
- **Sem `FC` sob `forwardRef`/`memo`** — tipe pelos generics do wrapper:

  ```tsx
  const Input = forwardRef<HTMLInputElement, Props>((props, ref) => { ... });
  const ExpensiveList = memo<Props>((props) => { ... });
  ```

- **O tipo de props se chama exatamente `Props`**, colocado. `<ComponentName>Props` só sob duas
  pressões: (1) precisa ser **exportado**; (2) o **arquivo declara vários componentes** (`Card`,
  `CardHeader`, `CardBody`) e `Props` colidiria. Fora delas, é desvio.
- **Callbacks/helpers com vários argumentos** seguem a regra geral de argumento.

## Manipuladores de evento

- **Função declarada = `handle<EventName>`; prop de callback = `on<EventTrigger>`.**

  ```tsx
  // Pai — dono da lógica
  const CustomerCard: FC<Props> = ({ customer }) => {
    const handleSelect = (customerId: string) => { ... };
    return <SelectButton onSelect={handleSelect} />;
  };

  // Filho — embrulha a prop no próprio handler local
  const SelectButton: FC<Props> = ({ onSelect }) => {
    const handleClick = () => {
      trackClick();
      onSelect(currentId);
    };
    return <button onClick={handleClick}>Select</button>;
  };
  ```

- A separação evita colisão de nome em toda a árvore e diz onde a lógica mora: `handle*` é o
  executor, `on*` é integração injetada de cima.
- **Filho compõe, não renomeia.** `handle<Event>` local que chama a prop `on<Event>` é o padrão
  esperado.

A mesma regra vale em hooks (`08-hooks.md`).
