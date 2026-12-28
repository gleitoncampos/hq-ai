# Consts, types, schemas

Camadas pequenas e majoritariamente planas, sob as regras de promoção de `01-modelo-mental.md`.

## Types (`types/` compartilhado)

- Reservado a tipos usados por **múltiplas** features (`types/customer.ts`).
- Tipo local de feature fica ao lado dela como `types.ts` (`services/customer/types.ts`). Régua de
  promoção: segundo consumidor real numa feature genuinamente separada — não "parece genérico".

## Consts (`consts/` compartilhado)

- Arquivos planos kebab-case, **um assunto por arquivo** (`consts/order-status.ts`,
  `consts/checkout-view.ts`).
- Nunca arquivo "saco" misturando chave de storage, URL e formato de payload. Vários pares
  const/type num arquivo só se forem um assunto só.

### Sem `enum` — objetos `as const` em `SCREAMING_SNAKE_CASE`

- **Nunca `enum`/`const enum`.** Não são sintaxe apagável em compilação (direção
  `erasableSyntaxOnly`), então estão fora em todo lugar.
- Substituto: objeto `as const` + union derivada, no mesmo arquivo:

  ```ts
  export const ORDER_STATUSES = {
    pending: 'pending',
    paid: 'paid',
    cancelled: 'cancelled',
  } as const;

  export type OrderStatus = (typeof ORDER_STATUSES)[keyof typeof ORDER_STATUSES];
  ```

  O objeto carrega os valores de runtime; o tipo PascalCase anota parâmetros — juntos, não
  separados num `types.ts`.

## Schemas (zod)

`schema(s).ts` é arquivo de módulo normal: nasce colocado no módulo que valida e promove pelo ciclo
de vida. Dois casos distintos — não aplique a regra de um ao outro por reflexo:

- **`schemas.ts` da camada de service** (resposta externa — skill `servicos-frontend`): valida um
  payload externo, não garantido, contra um tipo `Response` declarado à mão; o tipo **nunca** é
  `z.infer` do schema.
- **`schema.ts` local da unidade** (formulário de componente, argumentos de CLI, arquivo de config):
  ao lado da entrada, singular, um schema por arquivo — vira `schemas.ts` só com 2+. Aqui o schema
  *é* a única autoridade da forma, então derivar o tipo é correto:
  `type ProfileTabValues = z.infer<typeof ProfileTabSchema>`.
- Schema pequeno de consumidor único pode ficar inline na entrada; extraia para `schema.ts` quando
  justificar.
- **Promoção** vai ao ancestral comum mais próximo; `schemas/` raiz só com reuso genuíno entre
  features, e agrupado por domínio.

Derivar tipo de valor/schema é correto em exatamente dois lugares — o substituto de enum `as const`
e o schema de input local — porque cada um é a única fonte de verdade da própria forma. Resposta de
service não é: o payload é externo, então tipo e schema ficam desacoplados para a validação cruzada
ter significado.
