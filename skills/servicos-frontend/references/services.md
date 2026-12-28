# Pick: Services

**Um pick por projeto, não core.** O
modelo mental (skill `arquitetura-frontend`) não exige uma camada
de services — esta é uma forma opinativa que um projeto *escolhe* para
suas fronteiras com o mundo de fora. Adote e registre a adoção no
arquivo de ressalvas do projeto, ou deixe o código de fronteira na
forma de unidades simples — não adote pela metade em silêncio.

**Posição:** `services/<domain>/`, opcionalmente sob um nível de
agrupamento kebab-case (`services/<group>/<domain>/`) como qualquer
outra unidade. Totalmente livre de framework — a mesma forma serve um
app React, um serviço Node, ou uma biblioteca. Os princípios de
anatomia de módulo vêm do modelo mental, inalterados.

## O que conta como service

Não é sinônimo de "chamada HTTP" — *qualquer* fronteira em formato de
domínio entre o programa e algo fora do seu próprio controle:

- **Chamadas de API/HTTP** — costuma ser a maioria dos casos.
- **SDKs / integrações de terceiro** — as chamadas imperativas do SDK
  de um fornecedor embrulhadas atrás de `service.ts`, para que o SDK
  só seja importado dentro dessa pasta. A contrapartida operacional de
  `libs/` (skill `arquitetura-frontend`): `libs/<lib-name>/` guarda o lado
  em formato de biblioteca (init, config, lib-helpers),
  `services/<domain>/` as operações em formato de domínio construídas
  sobre ela.
- **Processamento em background/de dado** — um domínio cuja "resposta"
  é computação local (processamento de imagem/blob, encoding,
  comparação) em vez de uma ida-e-volta.
- **Requisições de recurso/plataforma** — APIs de plataforma atrás de
  um contrato tipado em vez de chamadas inline: navegador (permissões,
  storage, geolocalização) ou Node (filesystem, processos filho, info
  de SO), igualmente.
- **Eventos / mensageria entre contextos** — um domínio que despacha
  ou escuta em vez de buscar: `window.postMessage` para um frame pai,
  uma fila de mensagem, um event bus. Nenhum HTTP envolvido; mesma
  forma.

O teste: cruza uma fronteira fora do próprio controle do programa
(rede, SDK, API de plataforma, outro processo/janela/frame) onde quem
chama se beneficia de um contrato estável, trocável e tipado? Então é
um service.

## Forma base

```txt
services/<domain>/
  service.ts     # as operações — chamadas HTTP/SDK, despacho de evento, processamento
  types.ts       # <MethodName>Request / <MethodName>Response — declarado na mão, nunca z.infer'do
  schemas.ts     # schemas zod validando respostas — <methodName>Schema (só domínios de rede)
  hooks.ts       # opcional, só camadas de UI — wrappers de data-fetching de framework (ex.: react-query)
  helpers/       # opcional — helpers específicos do domínio
  index.ts       # barril — consumidores nunca alcançam os arquivos acima
```

Operações são **funções exportadas simples** (no máximo agrupadas num
objeto plano para namespacing) — nunca uma `class XService`. Uma
classe acopla toda operação a uma instância compartilhada; funções
simples mantêm cada uma independente e trocável individualmente.

O `service.ts` plano é o padrão para domínios finos — um punhado de
métodos que majoritariamente embrulham uma chamada de cliente. Não é
construído para teste unitário isolado, e está tudo bem: não há nada
num wrapper fino que valha a pena testar isoladamente. Quando um
domínio cresce demais para isso, veja "Domínios complexos" abaixo.

## Domínios complexos: aposente o `service.ts`, vá fractal

Uma vez que as operações de um domínio carregam lógica real que vale
testar unitariamente e isoladamente — mapeamento, ramificação,
retries, composição em múltiplos passos —, o módulo escala para a
forma fractal do
modelo mental (skill `arquitetura-frontend`): `service.ts` se aposenta,
o domínio se torna um módulo de agrupamento, e cada operação é sua
própria unidade de sub-service atrás do mesmo barril de entrada:

```txt
services/<domain>/
  index.ts                     # barril — o contrato público não muda
  types.ts                     # pares Request/Response, como antes
  schemas.ts
  hooks.ts                     # opcional, só camadas de UI — inalterado
  services/                    # um sub-service por operação
    <method-name>/
      index.ts                 # a operação — uma função exportada simples
      <method-name>.spec.ts    # teste unitário contra esta operação, isolada
      helpers/                 # passos privados desta operação
      __test__/                # fixtures/mocks só desta operação
    <other-method>/
  helpers/                     # passos compartilhados por 2+ operações — promoção de irmão, como em todo lugar
```

- **Consumidores não conseguem notar a diferença.** O barril exporta
  as mesmas funções com os mesmos contratos Request/Response — ir
  fractal é um reshape interno, nunca uma mudança de API, e pode
  acontecer gradualmente (um método sai; o resto fica em `service.ts`
  até ser tocado).
- **Remover um método é deletar uma pasta.** Cada operação está
  totalmente isolada — sua lógica, helpers, spec e fixtures moram
  todos no próprio `services/<method-name>/`, pelo "deletável pela
  pasta" do modelo mental.
- **O gatilho é teste unitário**, não tamanho — e o split é o que
  torna o teste pequeno: importa uma função simples, mocka um caminho
  de módulo, um payload de fixture do próprio `__test__/` da operação
   em vez de construir ou mockar uma
  instância de classe, e em vez de cavar uma pilha de mock em nível de
  domínio inteiro.
- **Posição de helper segue o ciclo de vida de escopo, como em todo
  lugar.** Um passo usado por uma operação mora no `helpers/` dessa
  operação; no momento em que uma operação irmã precisa dele, ele é
  promovido para o `helpers/` do domínio — nunca alcançado de dentro
  da pasta de uma operação para a de outra. Quando operações são
  removidas, demova o que elas deixam para trás — veja "demova quando
  os consumidores desaparecem" no
  modelo mental (skill `arquitetura-frontend`).

## Nomenclatura: `Request`/`Response`, nunca `DTO`

- Nenhum sufixo `DTO`, em lugar nenhum da camada de service.
- Types são `<MethodName>Request`/`<MethodName>Response`, casando
  exatamente com o método: `getOrderItems` → `GetOrderItemsRequest` /
  `GetOrderItemsResponse`.
- **Um par por método, escopado a ele** — nenhuma forma genérica
  compartilhada em silêncio (e acoplada) entre métodos não
  relacionados.

## Params e types de retorno explícitos, sempre

Todo método declara seu próprio type de params (um único parâmetro
objeto pela regra geral de argumento do modelo mental)
e um type de retorno explícito — nunca deixado para ser inferido de
`response.data`. É isso que deixa qualquer chamador saber a forma
exata sem rastrear a implementação.

## Devolva types de contrato interno, nunca o type do próprio mecanismo

- Devolva `<MethodName>Response` (ou ocasionalmente um
  primitivo/`Blob`) — nunca o wrapper subjacente: o envelope de um
  cliente HTTP (`AxiosResponse<T>`, o `Response` do Fetch), o objeto
  de resultado de um SDK, ou um type de plataforma (`PermissionStatus`,
  `MediaStream`, um `fs.Stats`).
- Desembrulhe o envelope (`.data`, `.json()`, o payload de um
  callback) dentro do próprio método. Trocar o cliente, a versão do
  SDK ou a API de plataforma nunca pode repercutir além de
  `service.ts`.

## Valide respostas externas com zod

Vale para domínios cujo dado cruza uma fronteira de confiança (rede,
outro processo). Computação local e resultados de plataforma já
tipados não precisam de um `schemas.ts` — não há payload não
confiável para validar.

- Um método novo ou refatorado ganha um schema em `schemas.ts`,
  batizado `<methodName>Schema` (camelCase, casando com o método), e
  `.parse()`a a resposta crua por ele antes de retornar. Sem isso, o
  type `Response` é só uma afirmação em tempo de compilação sobre um
  payload que ninguém verificou em runtime.
- **Não derive o type TS do schema** (sem `z.infer`). `types.ts` é
  declarado na mão; `schemas.ts` é um portão de runtime independente.
  Mantê-los separados significa que um ajuste de schema não consegue
  mudar o type público em silêncio — eles são verificados um contra o
  outro, não gerados um do outro.
- **Descarte o que o schema não declara** (`.strict()` ou um parse
  equivalente que estreita a forma), para que campos extras que a
  fonte retorna não entrem silenciosamente carona no estado do
  programa.

## Passagem de signal em leituras canceláveis

Todo método que lê dado pela rede recebe `signal: AbortSignal` no
próprio type Request — para injeção automática de uma camada de
data-fetching, ou um chamador abortando direto. Mutações, despachos
fire-and-forget e computação síncrona não precisam disso; não há nada
em trânsito para abortar.

---

Acompanhe qualquer diferença entre o estado atual de uma base de
código e este doc no arquivo de ressalvas desse projeto — corrija
oportunisticamente ao tocar um método por outro motivo, não faça
refactor em massa da camada só para satisfazer o doc.
