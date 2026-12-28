---
name: servicos-frontend
description: Use ao criar ou refatorar chamada de API, embrulhar SDK de terceiro ou API de plataforma (permissões, storage, geolocalização, filesystem), tratar `postMessage`/eventos e processamento pesado local, ou revisar service existente. NÃO use para pasta e nomenclatura geral (arquitetura-frontend), cache e estado do dado (frontend-ui-engineering) nem teste (react-testing).
---

# Camada de services — a fronteira com o mundo de fora

## O que conta como service

Não é sinônimo de "chamada HTTP". O teste é: **cruza uma fronteira fora do controle do programa**
— rede, SDK, API de plataforma, outro processo/janela/frame — onde o chamador ganha com um contrato
tipado, estável e trocável? Então é service. Entram SDK de terceiro, processamento local pesado
(blob, encoding, comparação), permissão de browser, filesystem de Node e barramento de eventos
(`window.postMessage`) do mesmo jeito que um GET.

**Services é um pick, não é núcleo.** O projeto adota e registra a adoção no arquivo de ressalvas
(caveats) — ou deixa o código de fronteira como unidade comum. Meia adoção silenciosa é o pior dos dois.

## Regras

- **Shape base:** `services/<dominio>/` com `service.ts`, `types.ts`, `schemas.ts` (só domínio de
  rede), `index.ts` como barrel e `hooks.ts` opcional em camada de UI. Consumidor nunca alcança
  nada além do barrel.
- **Operações são funções exportadas puras** — no máximo agrupadas num objeto simples. Nunca
  `class XService`: classe amarra toda operação a uma instância compartilhada.
- **`<Metodo>Request` / `<Metodo>Response`, nunca `DTO`.** Um par por método, casando com o nome
  exato do método. Nada de forma genérica compartilhada entre métodos não relacionados.
- **Params e retorno explícitos.** Um único parâmetro objeto; tipo de retorno declarado, nunca
  inferido de `response.data`.
- **Retornar contrato interno, nunca o envelope do mecanismo.** Nada de `AxiosResponse<T>`, do
  `Response` do fetch, do tipo próprio do SDK ou de tipo de plataforma (`PermissionStatus`,
  `MediaStream`). Desembrulhar dentro do método — trocar cliente ou versão de SDK não pode vazar
  para fora da pasta.
- **Resposta externa passa por zod.** Schema em `schemas.ts` chamado `<metodoEmCamelCase>Schema`, e
  `.parse()` antes de retornar. **Sem `z.infer`:** o tipo é declarado à mão e o schema é um portão
  de runtime independente — é o cruzamento entre os dois que tem valor. Descartar campo que o
  schema não declara, para o extra da origem não entrar no estado do programa às escondidas.
- **Leitura de rede aceita `signal: AbortSignal`** no Request. Mutation, disparo fire-and-forget e
  computação síncrona não precisam — não há nada em voo para abortar.
- **Domínio que ganhou lógica de verdade vira fractal.** Quando uma operação tem mapeamento,
  ramificação, retry ou composição que merece teste unitário isolado: `service.ts` se aposenta e
  cada operação vira `services/<dominio>/services/<nome-do-metodo>/` com `index.ts`, spec,
  `helpers/` e `__test__/` próprios. O gatilho é **testabilidade, não tamanho**. O barrel não muda,
  então o consumidor não percebe, e a migração pode ser um método por vez.
- **Helper segue o ciclo de escopo:** passo usado por uma operação mora na `helpers/` dela; no
  momento em que a operação irmã precisa, sobe para a `helpers/` do domínio. Uma operação nunca
  alcança a pasta da outra.

## Fluxo obrigatório

1. **Antes de escrever:** confirmar no arquivo de ressalvas do projeto que o pick de services foi
   adotado. Não foi → perguntar antes de introduzir a camada.
2. **Método novo:** `types.ts` (Request/Response à mão) → `schemas.ts` (se cruza rede) →
   implementação que desembrulha o envelope e dá `.parse()` → export pelo barrel.
3. **Método existente:** ler o domínio inteiro, listar as divergências contra a lista acima, e
   corrigir as que estão no caminho da tarefa. O resto é registro no arquivo de ressalvas —
   **nunca refatoração em massa da camada só para satisfazer o doc**.
4. **Revisão** (só onde o projeto adotou o pick; o checklist geral é o da skill `arquitetura-frontend`):
   - [ ] Domínio novo → `service.ts` + `types.ts` + barrel `index.ts` (+ `schemas.ts` se valida
         resposta externa).
   - [ ] Método novo/refatorado: `Request`/`Response` sem `DTO`, params e retorno explícitos,
         retorna só contrato interno (nunca `AxiosResponse`, `Response` do fetch ou tipo do SDK),
         `.parse()` por `<metodo>Schema` (tipo sem `z.infer`), `signal: AbortSignal` em leitura de rede.
   - [ ] Operações são funções exportadas puras, nunca `class XService`. Domínio cujas operações
         justificam teste unitário isolado vira fractal (`services/<dominio>/services/<metodo>/`, spec
         e fixtures em `__test__/` próprios, passo compartilhado na `helpers/` do domínio) em vez de
         um `service.ts` monolítico.

## Detalhe completo

`references/services.md` — os cinco tipos de fronteira com exemplo, o shape fractal inteiro, por que
`z.infer` destrói o cruzamento tipo × schema, e o que muda (nada) para o consumidor na virada.

## Formato de saída

1. **Divergências do domínio** contra o padrão (ou "nenhuma")
2. **Alteração aplicada**
3. **Lacunas deixadas de propósito**, com o motivo e onde foram registradas
