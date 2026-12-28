---
name: arquitetura-frontend
description: >-
  Use quando a dúvida for estrutural em projeto TypeScript/React (ou TypeScript puro): criar módulo
  ou arquivo novo e escolher a pasta, promover código que ganhou um segundo consumidor, apagar
  feature, montar rota ou página, publicar lib, e revisar PR que mexe em estrutura, barrel, casing,
  ordem de import ou alias `~/*`. NÃO use para decidir onde um estado vive nem para UI e estilo
  (frontend-ui-engineering), para camada de boundary/API (servicos-frontend) nem para escrever
  teste (react-testing).
---

# Arquitetura de código frontend — colocation fractal

## A ideia em uma linha

Colocation por feature/unidade, **nunca** por tipo de arquivo. Toda unidade é uma pasta com um único
ponto de entrada; tudo que só ela usa mora dentro dela; a mesma regra se reaplica em qualquer
profundidade.

## Regras inegociáveis

1. **Um barrel por módulo.** `index.ts(x)` é o único arquivo que pai ou irmão importa. Alcançar
   `.../helpers/x` de fora do módulo é violação de camada.
2. **Nasce no escopo que precisa.** Helper/tipo/const nasce dentro do módulo que o usa, e o
   container (`utils.ts`, `helpers/`) é criado no primeiro uso — nunca pré-colocado em pasta
   compartilhada "porque um dia reusa".
3. **Sobe um degrau por vez — e desce igual.** Segundo consumidor real → ancestral comum mais
   próximo. Pasta raiz compartilhada só quando o ancestral comum **é** a raiz, e lá dentro agrupada
   por domínio, nunca solta. Consumidor sumiu → demote para quem sobrou; zero consumidores → apaga.
4. **Casing é sinal, não estilo.** kebab-case é a base. Só duas exceções registradas: pasta de
   componente em `PascalCase` e spec de hook em `camelCase`. Exceção não documentada é deriva.
5. **Componente, hook e context nascem já em pasta própria** (`index.tsx`/`index.ts` de entrada) —
   não existe estágio de arquivo solto. Helper, const e tipo nascem soltos e só viram pasta ao
   acumular 2+ arquivos relacionados.
6. **Mais de um argumento → um único objeto.** O tipo chama `Params` (`Props` em componente);
   `<Nome>Params`/`<Nome>Props` só quando precisa ser exportado ou quando há colisão no arquivo.
7. **Nunca `enum` do TS.** Objeto `SCREAMING_SNAKE_CASE` `as const` + union derivada ao lado, no
   mesmo arquivo.
8. **Biblioteca externa embrulhada em `libs/<pacote>/`** — init, config e lib-helpers. Teste: o
   arquivo morreria junto com o pacote? Então é `libs/`, não `utils/`.
9. **Import: `~/*`, nunca `@/*`.** Grupos separados por linha em branco, externos primeiro com
   `react` na frente, relativos por último do mais distante ao mais próximo. `import React` e
   `React.FC` são proibidos.

## Que camadas adotar

| Projeto | Ler |
|---|---|
| Serviço/worker/CLI em Node | só o núcleo (01–06) — nenhum adapter |
| App web React com roteamento manual | núcleo + React (07–09) + `10-adapter-react-router.md` |
| Biblioteca publicada (Vite lib mode) | núcleo (+ React se distribuir componentes) + `11-adapter-vite-lib.md` |
| Alvo sem adapter (ex.: Next.js) | núcleo (+ React onde houver JSX); escrever o adapter quando o primeiro projeto o definir |

Padrões opcionais (ex.: a camada de services da skill `servicos-frontend`) são escolha do projeto
e ficam registrados no arquivo de ressalvas dele.

## Mapa dos references — ler o que a tarefa exige, não a pasta inteira

| A pergunta da vez | Ler |
|---|---|
| Onde esse arquivo mora? Quem pode importar quem? | `references/01-modelo-mental.md` |
| Que casing usar neste arquivo/pasta? | `references/02-nomenclatura.md` |
| Helper solto ou pasta? Que nome de arquivo? | `references/03-helpers-utils.md` |
| Const, tipo, schema zod, substituto de `enum` | `references/04-consts-e-types.md` |
| Config/init de biblioteca de terceiro | `references/05-libs.md` |
| Ordem do bloco de import, alias × relativo | `references/06-imports.md` |
| Anatomia de componente, `FC`/`forwardRef`, `Props`, handlers | `references/07-componentes.md` |
| Anatomia de hook, `Params`, spec em camelCase | `references/08-hooks.md` |
| `context.ts` + `provider.tsx` + `hook.ts`/`hooks/` | `references/09-contexts.md` |
| Rota nova, guard, árvore `pages/`, casing das pastas de página | `references/10-adapter-react-router.md` |
| Pacote publicado: entry points, `exports`, build | `references/11-adapter-vite-lib.md` |
| Revisar PR que mexe em estrutura | `references/checklist-revisao.md` |
| Como o projeto registra fiação, exceção e desvio conhecido | `references/arquivo-de-ressalvas.md` |

## Fluxo obrigatório

### 1. Código novo
Decidir a pasta **antes** da primeira linha, por `01-modelo-mental.md`. Unidade nova nasce como
pasta com entrada. Nada de arquivo avulso largado na raiz de `components/`, `hooks/` ou `utils/`.

### 2. Código que já existe — auditar antes de editar
1. Ler o **módulo inteiro** (a pasta, não só o arquivo aberto).
2. Rodar `references/checklist-revisao.md` — seção Núcleo sempre, seção React onde se aplica.
3. Listar as divergências antes de tocar no código: o que está, o que deveria ser, qual doc
   justifica.
4. Corrigir o que está no caminho da tarefa. O resto vira registro, não refatoração em massa —
   conserto oportunista quando a área for tocada por outro motivo.

### 3. Apagar feature
Deletar a pasta não fecha a tarefa: o que ela tomou emprestado desce de escopo (demote) ou morre.
Código parado acima do uso real se disfarça de "compartilhado" e atrai acoplamento novo.

### 4. Desvio é registrado, nunca silencioso
Divergência intencional vai na descrição do PR **e** no arquivo de ressalvas do projeto. Sem
registro, a próxima sessão ou "conserta" o que era decisão, ou copia o desvio achando que é o padrão.

## Formato de saída ao mexer em estrutura

1. **Divergências encontradas** (ou "nenhuma — estrutura já segue o padrão")
2. **Alteração aplicada** (a pedida + os ajustes de estrutura)
3. **Desvios que ficaram**, cada um com o motivo e onde foram registrados
