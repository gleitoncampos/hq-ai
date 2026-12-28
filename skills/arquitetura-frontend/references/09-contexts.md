# Contexts — estado transversal

**Posição fractal.** No escopo que possui o estado — `contexts/<domain>/` na raiz do app ou o
`contexts/` de uma página/feature, mesma forma.

Mesma anatomia de componente e hook, com um arquivo extra: **`provider.tsx` é o equivalente ao
`index.tsx`** — o `helpers/` extraído dele e os hooks que ele possui seguem as regras de componente.

## Forma

```txt
contexts/<domain>/
  context.ts        # createContext<T>() + tipo do context
  provider.tsx      # o Provider — o "index.tsx" deste módulo
  helpers/          # funções puras extraídas do provider.tsx
    <kebab-name>.ts

  # exatamente um hook próprio (o consumidor) → plano:
  hook.ts

  # 2+ hooks próprios (exportados ou internos) → hook.ts se aposenta, tudo vai para:
  hooks/
    use-<domain>-context/   # o hook consumidor — forma de hook (08-hooks.md)
    use-<name>/             # outro hook que o context possui
```

## Regras

- **Gatilho de `hooks/` é "o módulo possui 2+ hooks"** — não "o provider chama hooks". Hooks nativos
  do React e de outros módulos não contam. Com um hook só, fica `hook.ts` plano, por mais complexo
  que seja o provider.
- **Hook consumidor** (`useContext` + erro quando usado fora do provider) chama
  `use-<domain>-context` dentro de `hooks/`; como `hook.ts` plano dispensa sufixo.
- **Barrel `index.ts` não é obrigatório** — consumidores importam `context`, `provider` e o hook
  direto. Mais solto que o resto de propósito; o projeto pode exigir barrel — registre a escolha no
  arquivo de ressalvas.
