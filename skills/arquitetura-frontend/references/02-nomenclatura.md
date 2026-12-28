# Nomenclatura — casing é um sinal

Casing diz ao leitor que tipo de unidade ele vê antes de abrir. O padrão para **tudo** é
**kebab-case**; o que não for kebab-case é *desvio registrado* carregando significado.

## Regras do núcleo

| O quê | Casing | Exemplo |
| --- | --- | --- |
| Pasta (unidade ou agrupamento) | `kebab-case` | `orders-and-tags/`, `validate-data/` |
| Arquivo de entrada da unidade | sempre `index.ts` — nunca `<unit-name>.ts` solto ao lado de irmãos | `send-trace/index.ts` |
| Arquivo de helper | `kebab-case`, verbo primeiro | `format-phone-number.ts` |
| Spec de helper | `<kebab-name>.spec.ts`, casando com o arquivo testado | `format-phone-number.spec.ts` |
| Arquivo de const/config | `kebab-case`, um assunto por arquivo | `order-status.ts` |
| Valor const (substituto de enum) | `SCREAMING_SNAKE_CASE`, objeto `as const` | `ORDER_STATUSES` — ver `04-consts-e-types.md` |
| Arquivo só de tipo | `kebab-case`, isolado ou `types.ts` no módulo | `types/customer.ts`, `<unit>/types.ts` |
| Pasta de lib de terceiro | `kebab-case`, casando com o pacote | `libs/react-query/` |

- **A spec espelha o identificador que o teste importa.** Em unidade kebab-case é o nome do
  arquivo; quando a camada exporta identificador com outro casing, a spec segue o identificador.

## Desvios são registrados por camada

Uma camada pode declarar desvio de casing quando ele carrega informação. A camada React registra
exatamente dois:

1. **Pasta de componente em `PascalCase`** com entrada `index.tsx` — PascalCase *significa*
   "renderiza JSX" (`07-componentes.md`).
2. **Spec de hook em `camelCase`**, casando com o hook exportado, dentro de pasta `use-*/`
   kebab-case (`08-hooks.md`).

Todo o resto continua kebab-case. Desvio novo precisa ser documentado na sua camada, com o sinal
que carrega; exceção de casing não documentada é deriva silenciosa.
