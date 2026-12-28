# Libs — integração de biblioteca externa

**Posição:** `libs/<lib-name>/`, uma pasta kebab-case por pacote, com o nome dele. Casa única de
tudo que existe *por causa de* um pacote: init, config e lib-helpers. Código de app não toca a
superfície de setup da biblioteca direto, e helper em formato de lib não vaza para `utils/`.

## O que mora aqui

- **Init por efeito colateral → `index.ts`**, importado uma vez:

  ```txt
  libs/sentry/index.ts   # Sentry.init({...}) no load do módulo
  libs/i18n/index.ts     # i18n.use(...).init({...}) no load do módulo
  ```

- **Export de config/valor nomeado → arquivo com o nome do que fornece**, importado direto:

  ```txt
  libs/react-query/query-client.ts   # export const queryClient = new QueryClient({...})
  ```

- **Lib-helpers → funções moldadas na API da biblioteca** (wrapper, preset, adapter). Mesmas regras
  de arquivo dos helpers: kebab-case, verbo primeiro onde couber, uma família por arquivo, plano até
  2+ arquivos justificarem `helpers/`:

  ```txt
  libs/react-select/react-select-theme.ts
  libs/date-fns/format-with-locale.ts
  ```

Import direto (`from '~/libs/react-query/query-client'`) é esperado — `libs/` não precisa de
barrel; `index.ts` aqui é reservado ao init por efeito colateral.

## Regras

- **Nunca chame init/config/setup da biblioteca do código de app.** Embrulhe uma vez em
  `libs/<lib-name>/`; upgrade ou troca fica contido numa pasta.
- **Teste `libs/` × `utils/`: o arquivo seria deletado se o pacote saísse?** Sim → lib-helper em
  `libs/<lib-name>/`. Função pura sem import da biblioteca → `utils/`.
- **`libs/` tem a forma da biblioteca, não do domínio.** Operação de domínio que por acaso usa o
  pacote (buscar clientes, mandar evento) não mora aqui — com a camada de services adotada, vai em
  `services/<domain>/`.
- Pasta `libs/` focada num pacote só; acumulou assuntos não relacionados → divida por assunto.
