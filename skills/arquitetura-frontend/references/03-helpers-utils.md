# Helpers / utils

**Posição fractal.** Helpers moram no escopo que precisa deles — o `utils.ts`/`helpers/` da
unidade, um `utils/` de feature ou o `utils/` raiz — pelo ciclo de vida de `01-modelo-mental.md`.
São a única unidade que **não** é pasta-por-unidade por padrão: nasce arquivo plano e vira pasta
quando arquivos relacionados se acumulam.

## Forma: propósito único (padrão)

```txt
utils/
  format-phone-number.ts        # uma família de função por arquivo, kebab-case, verbo primeiro
  format-phone-number.spec.ts   # teste colocado — opcional, nunca em __tests__/
```

## Forma: agrupado (a partir de 2+ arquivos relacionados)

```txt
utils/<kebab-group-name>/
  index.ts                      # barrel — reexporta as funções públicas do grupo
  <kebab-name>.ts
  <kebab-name>.spec.ts
```

## Regras

- **Arquivo kebab-case, verbo primeiro**: `format-phone-number.ts`, `merge-order-notes.ts`.
- **Sem prefixo `get`.** `get` é reservado a métodos/acessores de classe e wrappers de HTTP GET na
  camada de API. Helper puro usa o verbo do que faz — `format-`, `parse-`, `build-`, `resolve-`,
  `extract-`, `find-`, `select-`: `resolve-initial-tab.ts`, não `get-initial-tab.ts`. Vale para nome
  de função e de arquivo, e se estende a hooks e seus helpers.
- **Plano → pasta só a partir de 2+ arquivos relacionados**, nunca preventivamente.
- **Uma família de função por arquivo.** Nada de arquivo "saco" por substantivo genérico
  (`helpers.ts`, `auth.ts` com 20 assuntos).
- **Helper de uma única unidade fica no `helpers/`/`utils.ts` dela**; promove só com segundo
  consumidor genuinamente separado.
- **Mais de um argumento → parâmetro objeto, tipo chamado exatamente `Params`.**
  `<functionName>Params` só se o tipo precisa ser exportado ou se o arquivo tem várias funções e
  `Params` colidiria.
- **Specs colocadas**; fixtures compartilhadas numa pasta local `__test__/` (escrita de teste: skill
  `react-testing`).
