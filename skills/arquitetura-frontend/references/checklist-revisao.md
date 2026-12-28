# Checklist de revisão

Para qualquer PR que toque estrutura. Cada item remonta a um reference — cite-o no feedback em vez
de reescrever a regra. Seção **Núcleo** sempre; seção **React** só onde estiver em jogo.

## Núcleo (Node, lib, app web)

- [ ] Nada fora de um módulo importa além do `index.ts(x)` dele (sem alcançar `helpers/`,
      `components/`, `hooks/` de fora). (`01-modelo-mental.md`)
- [ ] Helper/tipo/const novo nasce no escopo que precisa, em `helpers/`/`utils.ts` criado na
      primeira necessidade — não pré-posicionado "para depois". (`01`)
- [ ] Com segundo consumidor, promovido só até o ancestral comum mais próximo — não pulado para
      pasta raiz. (`01`)
- [ ] Código removido leva as sobras: compartilhado com um consumidor restante é demovido; com zero,
      apagado. (`01`)
- [ ] Código que pousa em pasta raiz compartilhada tem segundo consumidor real em feature separada e
      fica sob pasta de domínio, não solto. (`01`)
- [ ] Função com mais de um argumento recebe um único objeto. (`01`)
- [ ] Kebab-case em tudo, exceto desvios registrados por camada. (`02-nomenclatura.md`)
- [ ] Spec colocada ao lado da unidade, nunca em `__tests__/` raiz; fixtures compartilhadas num
      `__test__/` local.
- [ ] Tipo entre features → `types/`; tipo local → `types.ts` ao lado, não promovido por padrão.
      (`04-consts-e-types.md`)
- [ ] Nenhum `enum`/`const enum`; conjunto fixo é objeto `as const` `SCREAMING_SNAKE_CASE` + union
      derivada. (`04`)
- [ ] Config/init de biblioteca embrulhado em `libs/<lib-name>/`, nunca chamado do app; lib-helpers
      também lá, não em `utils/`. (`05-libs.md`)
- [ ] Relativos longos (`../../../`) trocados pelo alias de raiz. (`06-imports.md`)
- [ ] Bloco de import na ordem de grupos, sem `import React`/`React.FC`. (`06`)
- [ ] Desvio intencional apontado na descrição do PR e registrado no arquivo de ressalvas — nunca
      em silêncio.

## Padrões opcionais adotados

Só onde o arquivo de ressalvas do projeto registra a adoção. Camada de services: rodar o checklist
da skill `servicos-frontend`.

## Camada React

- [ ] Componente novo → pasta `PascalCase/`, entrada `index.tsx`, sem `ComponentName.tsx` solto.
      (`07-componentes.md`)
- [ ] Hook novo → pasta `use-<kebab-name>/`, entrada `index.ts(x)`. (`08-hooks.md`)
- [ ] Spec de componente `<ComponentName>.spec.tsx`; spec de hook `<hookName>.spec.ts(x)`.
- [ ] Componente é `const Name: FC<Props> = ...`, salvo `function` nomeado exigido por framework
      (lazy/default export) ou `forwardRef`/`memo` tipado pelos generics, sem `FC`. (`07`)
- [ ] Props se chama `Props`; argumento de hook se chama `Params` (`<Name>Props`/`<Name>Params` só
      para export ou colisão). (`07`, `08`)
- [ ] Hook declarado `const useX = (...) => ...`, nunca `function useX()`. (`08`)
- [ ] `handle*` para o que a unidade declara, `on*` para callback recebido. (`07`, `08`)
- [ ] Context com split `context.ts`/`provider.tsx`; pasta `hooks/` só com 2+ hooks próprios, senão
      `hook.ts` plano. (`09-contexts.md`)
- [ ] Estado global novo é genuinamente do app inteiro (senão context/estado local); slices de
      store são um `<domain>-slice.ts` por domínio. Onde o estado vive é da skill
      `frontend-ui-engineering`.
