# Arquivo de ressalvas do projeto

Os references desta skill são agnósticos de projeto. Tudo que é deste repositório — fiação,
isenções, exemplos de referência, desvios conhecidos — mora num único arquivo de ressalvas no
próprio repositório, para que os padrões fiquem intactos e as sessões futuras não "corrijam" uma
decisão nem copiem um desvio achando que é o padrão.

Regra de aplicação: desvio listado é registrado, não consertado em massa. Corrija oportunisticamente
ao tocar a área por outro motivo.

## Esqueleto

```md
# Ressalvas do projeto — <nome do repositório>

Camadas adotadas: núcleo + React + adapter <react-router | vite-lib | …>.
Padrões opcionais adotados: <services | nenhum>.

## Fiação
- Framework e roteamento: <ex.: Vite + React + TS; router em src/router/ (entrada, paths, tabelas, guards)>
- Alias: `~/*` → `src/*`, declarado em <tsconfig> e <bundler>
- Defaults de biblioteca: <ex.: query client em src/libs/react-query/query-client.ts — retry, refetch, staleTime>
- Estado: <biblioteca de store; legado em migração, se houver — nunca duas bibliotecas ao mesmo tempo>
- Restrições de runtime: <ex.: roda em iframe de terceiro → persistência no cliente com ressalvas>
- Testes: <runner, globals, ambiente; onde fica scaffolding de escala de app inteiro, se existir>
- Como o barrel é garantido: <lint | convenção e revisão>

## Isenções
- <pasta> — <motivo; ex.: template vendorizado, fora dos padrões>

## Exemplos de referência neste repositório
- Anatomia de componente em profundidade: <caminho>
- Spec de hook em camelCase: <caminho>
- Utils agrupados + fixtures locais: <caminho>
- Context com 2+ hooks / com `hook.ts` plano: <caminhos>
- Schema local com tipo `z.infer`: <caminho>
- Libs (init por efeito colateral; config nomeada): <caminhos>

## Desvios conhecidos
- <caminho> — <o que está × o que o padrão pede> — <motivo / decisão>

## Resolvido
- <desvio> → <como foi consolidado> (<data>) — evidência de que o padrão é retrofitado com o tempo.
```

Cada entrada leva o motivo. Desvio sem motivo registrado é sinalizado na revisão, nunca remodelado
em silêncio.
