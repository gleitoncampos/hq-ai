# Estrutura obrigatória do `PLANO-TRACKING.md`

O arquivo vive na raiz da pasta do projeto. Uma linha por evento.

**Campo em branco é dev interpretando sozinho** — e a interpretação dele vira dado errado
que ninguém percebe até a métrica não fechar. Se um campo não se aplica, escreva por que
não se aplica; não deixe vazio.

## Cabeçalho do arquivo

```markdown
# Plano de Tracking — <produto / jornada>

**Ferramenta:** <onde os eventos vão parar>
**Convenção de nome:** <o padrão adotado, com um exemplo>
**Idioma dos nomes:** <um só>
**Fonte canônica quando front e back podem disparar o mesmo fato:** <regra do projeto>
**Convenção herdada de:** <produto/aplicação consultada, ou "nenhuma — primeira do tipo">
**Divergências declaradas:** <lista, com motivo — ou "nenhuma">

## Identidade
- Identificador anônimo: <o que é, quando nasce>
- Momento do identify/alias: <quando, e o que acontece com o histórico anterior>
- Segunda pessoa na mesma sessão: <como é registrada>

## Máquina de estados
<tabela de `references/processo-assincrono.md`, seção 1 — ou "não se aplica: nenhuma etapa assíncrona">

## Eventos
```

## As nove colunas

| Coluna | O que preencher | Erro comum |
|---|---|---|
| **nome** | O nome exato do evento, como vai pro código | Nome com valor embutido (`_mobile`, `_erro`) |
| **etapa** | A etapa da jornada, não a tela | Preencher com o nome do componente |
| **o que responde** | A pergunta de negócio, em uma frase, com o dono entre parênteses | "métricas gerais" — sem pergunta, o evento não deveria existir |
| **trigger exato** | O momento preciso: qual ação, em qual condição, depois de qual resposta | "ao carregar a tela" — ambíguo entre montagem, dado pronto e render |
| **front/back** | Um dos dois, e **fonte canônica** se ambos podem disparar | Deixar os dois sem declarar qual manda |
| **propriedades** | Nome, tipo, valores possíveis, obrigatória ou não, **classificação de privacidade** | Propriedade sem valores possíveis vira string livre e não agrega |
| **arquivo de origem** | Caminho do arquivo onde o disparo vai morar | Apontar componente compartilhado sem dizer em que contexto vale |
| **fase** | Em que etapa da implementação entra | Tudo "fase 1" |
| **status** | `proposto` · `aprovado` · `implementado` · `validado` · `deprecated` | Marcar `implementado` sem o critério de aceite verificado |

## Exemplo de linha completa

```markdown
### `queue_abandoned`

- **etapa:** espera na fila
- **o que responde:** quantas pessoas desistem antes de serem atendidas, e depois de quanto
  tempo? (dono: produto)
- **trigger exato:** quando a conexão da fila é encerrada pelo lado do usuário — fechar a
  aba, voltar, ou perder a página por mais de 30s — **sem** ter recebido o evento de
  atendimento iniciado. Não dispara quando o próprio sistema redireciona.
- **front/back:** front (a intenção de sair só existe no cliente). Fonte canônica: front.
  O backend também percebe a queda de conexão, mas não distingue desistência de queda de
  rede — por isso não é ele quem responde esta pergunta.
- **propriedades:**
  | nome | tipo | valores | obrigatória | privacidade |
  |---|---|---|---|---|
  | `wait_seconds` | inteiro | 0+ | sim | sem dado pessoal |
  | `queue_position` | inteiro | 1+ | sim | sem dado pessoal |
  | `exit_reason` | enum | `tab_closed`, `navigated_back`, `timeout` | sim | sem dado pessoal |
- **arquivo de origem:** `<caminho do arquivo da fila>`
- **fase:** 1
- **status:** proposto
- **critério de aceite:** dispara exatamente 1 vez por sessão de fila; só quando não houve
  atendimento iniciado; `wait_seconds` sempre preenchido e > 0; **não** dispara em
  redirecionamento automático nem em recarga da página.
```

## Bloco de handoff de privacidade

No fim do arquivo, uma seção listando **toda** propriedade classificada como dado pessoal
ou sensível, com o status do parecer:

```markdown
## Handoff de privacidade

| Evento | Propriedade | Classificação | Status do parecer |
|---|---|---|---|
| ... | ... | dado pessoal | aguardando |

Instrumentação bloqueada para as propriedades acima até o parecer voltar.
```
