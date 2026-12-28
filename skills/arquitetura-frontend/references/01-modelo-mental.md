# O modelo mental — colocation fractal

Tudo o mais é consequência deste arquivo. Vale para qualquer projeto TypeScript — serviço Node, CLI,
biblioteca publicada, app web — porque nada aqui fala de renderização, roteamento ou bundling. É
sobre onde o código mora e quem pode importá-lo.

## Anatomia do módulo

Toda unidade — grupo de helper, service e, em React, componente, hook, context — é uma pasta com
um ponto de entrada público:

- **Um barrel, sempre.** `index.ts` é o único arquivo que irmão ou pai importa. Alcançar
  `import { x } from '.../helpers/x'` de *fora* do módulo é violação de camada — aplicável por lint
  ou, em fronteira de pacote, pelo mapa `exports` (`11-adapter-vite-lib.md`).
- **Deletável pela pasta.** Nada fora importa os internos; remover uma feature é deletar uma pasta.
- **Cresce sem renomear.** Começa como um `index.ts` e acumula helpers, specs e sub-unidades sem
  que o caminho de import mude.
- **Localidade acima de centralização.** Tipos e helpers ficam ao lado de quem os consome; só são
  promovidos quando aparece um segundo consumidor.
- **Fractal.** A mesma forma se reaplica em qualquer profundidade — o `helpers/` de uma unidade
  pode conter grupos com seu próprio `helpers/`. As regras não mudam por estar "fundo demais".

## Ciclo de vida de escopo

1. **Nasce no escopo que precisa dele** — nunca pré-posicionado num lugar central "porque pode ser
   reusado depois".
2. **Crie o container na primeira necessidade.** Não existe `helpers/`/`utils.ts`? Crie para a
   primeira função extraída — não deixe código no nível errado esperando um segundo arquivo.
3. **Promova só até onde for necessário** quando aparece reuso:
   - consumidor em escopo **ancestral** → ancestral comum mais próximo dos dois;
   - consumidor em escopo **irmão** → sobe um nível, para o pai compartilhado;
   - **pasta compartilhada de raiz** só quando o ancestral comum mais próximo *é* a raiz. "Pode ser
     reusado" não é a régua; um segundo consumidor real é.
   - É um hoist até o ancestral comum mais baixo, um passo por vez — não um salto direto para o
     lugar mais central.
4. **Demova quando os consumidores somem.** Remoção que deixa um helper/tipo/const compartilhado
   com um único consumidor → mova de volta para dentro desse consumidor; zero consumidores → apague.
   Código acima do uso real se lê como "compartilhado", fica protegido de limpeza e atrai
   acoplamento. Apagar uma feature não termina até o que ela pegou emprestado ser demovido ou removido.
5. **Alguns tipos de unidade pulam o estágio solto.** A camada React declara que componentes e
   hooks nascem já em pasta própria. Helpers/tipos/consts nascem soltos e só ganham pasta depois.
   Promoção e demoção valem para tudo.

## Regra geral de argumento

Vale para toda função em toda camada: **mais de um argumento → um único parâmetro objeto.** Um
argumento pode continuar posicional.

```ts
// um argumento — continua posicional
const formatPhoneNumber = (value: string) => { ... };

// mais de um — argumento objeto
type Params = { orderId: string; warehouseId?: string; notify?: boolean };
const shipOrder = ({ orderId, warehouseId, notify }: Params) => { ... };
```

O tipo se chama `Params`; a camada React o especializa como `Props` em componente.

## Pastas-raiz compartilhadas são protegidas

`utils/`, `types/`, `consts/` e, em React, `components/`, `hooks/` são a *última* parada da cadeia
de promoção, não destino padrão:

- **A régua é um segundo consumidor real numa feature genuinamente não relacionada** — não "parece
  genérico". Se os consumidores têm ancestral mais estreito, promova só até lá.
- **Mesmo na raiz, agrupe por domínio** (`utils/orders/`, `components/checkout/`), nunca arquivos
  soltos. Isso dá:
  - **nomes simples** — a pasta de domínio já desambigua;
  - **localização comunica suposição** — código sob uma pasta de domínio pode assumir o contexto
    dela; código direto na raiz não deve assumir nada.
