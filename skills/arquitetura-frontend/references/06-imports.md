# Imports

Ordem do bloco de import e alias de caminho. Como a regra do barrel, é garantida por convenção e
revisão, não por lint (sem regra `import/order`).

## O alias: `~/*`, nunca `@/*`

Prefixo absoluto **`~/*` → `src/*`**. `@/*` fica de fora porque `@` já significa *pacote npm com
scope* em todo bloco de import (`@reduxjs/toolkit`, `@tanstack/react-query`) e pode colidir com
pastas internas iniciadas por `@`; `@/...` deixaria interno e externo visualmente ambíguos. `~/`
não colide com nada.

Declarado em dois lugares sincronizados (ver `10-adapter-react-router.md`):

- `tsconfig.app.json` → `compilerOptions.paths: { "~/*": ["./src/*"] }`
- `vite.config.ts` → `resolve.alias: { '~': path.resolve(__dirname, 'src') }`

**Qual estilo de caminho — a forma que nomeia o escopo:**

- **`~/` para o que vive sob raiz compartilhada** (`~/utils`, `~/services`, `~/components`). Para
  módulo distante, nunca `../../../../` quando `~/` diz o mesmo.
- **Relativo dentro da subárvore da feature atual**: `./` para descendentes, `../` para ancestrais
  na mesma página/componente (seu `types.ts`, seu `contexts/`, o hook de um irmão). Mostra que a
  dependência é local à feature, não global.

## Ordem dos grupos

1. **Faixas de escopo do mais distante ao mais próximo:** externos, grupos `~/`, relativos por
   distância decrescente (`../../` antes de `../` antes de `./`).
2. **Dentro de cada faixa, a mesma sequência de camada:** assets/estilos → consts/utils/libs/routes
   → services/types → hooks/contexts → store → components. A pasta de uma unidade é uma miniatura
   de `src/`, então a faixa `./` se ordena como a `~/`.

Grupos separados por uma linha em branco:

```ts
// 1 — externos: react primeiro, resto em ordem livre
import { FC, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { cn } from '@acme/ui';

// 2 — assets e estilo global
import loginImage from '~/assets/images/login.png';
import '~/styles/pages/auth.scss';

// 3 — fundação: ~/consts, ~/utils, ~/libs
import { ORDER_STATUSES } from '~/consts/order-status';
import { tryParseJson } from '~/utils/try-parse-json';

// 4 — fronteira: ~/services (+ ~/types compartilhado)
import { OrderService } from '~/services/order';
import { CustomerFormInput } from '~/types/customer';

// 5 — unidades React compartilhadas: ~/hooks, ~/contexts
import { useToast } from '~/hooks/use-toast';
import { useCartContext } from '~/contexts/cart/hook';

// 6 — estado global: ~/store
import { useTypedSelector } from '~/store';

// 7 — componentes compartilhados: ~/components
import { LoadingCenter } from '~/components/loaders/LoadingCenter';

// 8 — relativos ao pai, ancestral mais distante primeiro
import { useMfa } from '../../contexts/mfa/hook';

import { CreateLinkProps } from '../types';

// 9 — faixa local (./): helpers/hooks/context antes, ./components por último, scss da unidade no fim
import { handleLoginError } from './helpers/login';
import { LoginForm } from './components/LoginForm';
import './custom-pagination.scss';
```

A ordem espelha o encamadamento: fundações puras, fronteira com o mundo externo, unidades React,
renderização — repetida em cada faixa relativa.

## Regras

- **Externos abrem o arquivo, `react` primeiro.** Ordem entre os demais é livre; não gaste diff
  alfabetizando.
- **Namespace global `React` proibido.** Nada de `import React from 'react'`, `import * as React`,
  `React.FC`, `React.useState`, `React.ReactNode`. Importe membros direto. O runtime automático de
  JSX não precisa de `React` no escopo, e import direto evita problemas de interop default/namespace.
- **Uma linha em branco entre grupos, nenhuma dentro.** Grupo não usado some; arquivo pequeno pode
  ter dois grupos.
- **Grupos de alias seguem a direção da dependência** — um grupo importa dos de cima, nunca dos de
  baixo. `~/utils` nunca importa `~/components`.
- **Código vendorizado** (template/layout de terceiro isento, listado no arquivo de ressalvas) entra
  no grupo da camada que representa; não ganha grupo próprio.
- **Relativos por último, distante → próximo**, com a sequência de camada repetida em cada faixa.
- **Efeito colateral de estilo nas bordas:** scss global com assets (grupo 2); scss da unidade no
  fim do bloco.
- **Sem lint, o revisor segura a linha.** Corrija a ordem quando já estiver mexendo nos imports do
  arquivo; não reordene arquivo intocado em PR não relacionado.
