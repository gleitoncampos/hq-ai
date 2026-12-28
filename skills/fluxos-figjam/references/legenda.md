# Legenda: padrão visual de fluxos e sitemaps

Chave de leitura de fluxos existentes e referência de forma/cor para todo fluxo ou sitemap novo.
Se o projeto tiver board de referência com legenda própria, ela prevalece; divergência com este
documento é sinalizada, não misturada.

## Dois padrões de board

- **Sitemap:** árvore mostrando a hierarquia de telas de uma plataforma inteira (o que existe e
  como se conecta), sem necessariamente detalhar toda a lógica condicional.
- **Fluxo:** sequência de início a fim de uma jornada específica, com todas as condicionais, erros
  e desvios passo a passo.

Um board pode ter os dois: primeiro o sitemap, depois os fluxos detalhados de jornadas dentro dele
(ver `references/exemplo-anotado.md`).

## Vocabulário de mercado (Mermaid) como base

A forma parte do vocabulário padrão de mercado (Mermaid/FigJam nativo), mais fácil de ler por quem
é de fora e de gerar. Por cima dele vale a semântica de cor abaixo. Formas que o mercado não cobre
(`SHIELD`, `OCTAGON`, `INTERNAL_STORAGE`, `SPEECH_BUBBLE`, `CHEVRON`) são adições desta convenção.

**Colisão resolvida:** no mercado `DIAMOND` é sempre "Decisão". Por isso Modal é `SPEECH_BUBBLE`, e
`DIAMOND` é a "Decisão genérica", fallback quando a decisão não é claramente técnica (`SHIELD`) nem
de configuração (`PARALLELOGRAM_RIGHT`), que são especializações dela. Board antigo que use
`DIAMOND` para Modal: ler como Modal e sinalizar.

## Formas

| Forma (`shapeType`) | Mermaid | Significado |
|---|---|---|
| `ELLIPSE` | `([Texto])` stadium | Início ou final de fluxo. Nomear "INÍCIO DO FLUXO" / "FINAL DO FLUXO". |
| `SQUARE` | `[Texto]` rectangle | Tela. Nomear "Tela: breve descrição". |
| `PREDEFINED_PROCESS` | `[[Texto]]` subroutine | Informação exibida dentro de uma tela (não é tela nova). Ex.: "Exibe: nome do operador". |
| `SPEECH_BUBBLE` | sem equivalente | Modal. Nomear "Modal: breve descrição". |
| `DIAMOND` | `{Texto}` rhombus | Decisão genérica. Pergunta objetiva de sim/não, ou aberta com 3+ desfechos (ver "Conectores"). |
| `SHIELD` | sem equivalente | Condicional "se → então" verificada pelo sistema; especialização técnica de decisão. Pergunta de sim/não. Ex.: "As permissões foram concedidas?". |
| `PARALLELOGRAM_RIGHT` | `[/Texto/]` entrada | Condicional de configuração/regra de negócio (ex.: "Fila habilitada?"); especialização de configuração de decisão. |
| `PARALLELOGRAM_LEFT` | `[\Texto\]` saída | Saída de dado: o sistema exibe/exporta algo. |
| `ROUNDED_RECTANGLE` | `(Texto)` | Botão, ação do usuário, **ou passo do sistema que não é tela** (processar, chamar, calcular). Quem executa é dito pela cor de papel, não pela forma. Gravação em base é `ENG_DATABASE`. Ex.: "Botão - entrar", "Sistema valida token". |
| `TRAPEZOID` | `[/Texto\]` | Operação manual, fora do sistema. |
| `ENG_DATABASE` | `[(Texto)]` cylinder | Banco de dados / storage. Cor fixa. |
| `OCTAGON` | sem equivalente | Aviso ou erro (a cor decide). Cor fixa. |
| `INTERNAL_STORAGE` | sem equivalente | Feature/capacidade do sistema. Cor fixa, cinza. |
| `CHEVRON` uso 1: nota lateral | `>Texto]` | Nota/comentário, não é passo. Cor fixa: branco + traço tracejado (o tracejado diz "não é nó do fluxo"). |
| `CHEVRON` uso 2: rótulo de conjunto | `>Texto]` | Entrada num bloco nomeado, **inline no meio do conector principal**, preenchimento **Teal** sólido. Nomear "CONJUNTO: [código] — [nome]". Nunca `TEXT` solto para esse fim. |

## Cores

### Cor de papel (herdada): o dono/executor do passo

Aplica-se a `ELLIPSE`, `SQUARE`, `PREDEFINED_PROCESS`, `SPEECH_BUBBLE`, `DIAMOND`, `SHIELD`,
`PARALLELOGRAM_RIGHT`, `PARALLELOGRAM_LEFT`, `ROUNDED_RECTANGLE`, `TRAPEZOID`. Na legenda genérica
essas formas ficam em cinza-claro `rgb(230,230,230)`; a cor real só vai na instância concreta.

A **tabela de papéis é parâmetro do projeto**: confirmar quem são os papéis antes de gerar. Modelo
padrão:

| Preset FigJam | Papel (exemplo) | RGB |
|---|---|---|
| **Light Orange** | Usuário final | `255,224,194` |
| **Light Green** | Administrador | `205,244,211` |
| **Green** (forte, de propósito) | Papel de destaque (ex.: dono da conta) | `102,213,117` |
| **Light Blue** | Operador/atendente | `194,229,255` |
| **Light Purple** | O próprio sistema/plataforma | `220,204,255` |

**Preset, não só matiz:** o color picker do FigJam tem a versão `Light` (pastel, correta) e a
versão forte do mesmo matiz. Usar a forte é o erro mais comum e só aparece como erro de tom.
Conferir o nome do preset. Só o papel de destaque usa a variante forte.

### Cor fixa: a cor é o significado

Aplica-se a `OCTAGON`, `INTERNAL_STORAGE`, `ENG_DATABASE`, `CHEVRON` e aos marcadores de fim.

| Preset | Significado | RGB |
|---|---|---|
| **Light Red** (`OCTAGON`) | Erro | `255,205,194` |
| **Light Yellow** (`OCTAGON`) | Aviso | `255,236,189` |
| **Gray** (`INTERNAL_STORAGE`) | Feature | `179,179,179` |
| **Gray** (`ENG_DATABASE`) | Banco de dados / storage | `179,179,179` |
| **White** + traço tracejado (`CHEVRON`) | Nota lateral | branco, traço cinza tracejado |
| **Black** (`ELLIPSE`) | Final do fluxo | `30,30,30` |
| **White**/sem preenchimento (`ELLIPSE`) | Continuação em outro fluxo/board | `255,255,255` |

`OCTAGON` é sempre `Light Red`/`Light Yellow`, nunca `Red`/`Yellow` lisos.

### Cor do texto: derivada do fundo

- Fundo `Light`, `White`, `Green` forte ou `Gray` → texto **escuro** (`rgb(30,30,30)`).
- Fundo `Black` → texto **branco**.

Para todo nó alterado (troca de cor, criação, nó herdado de cópia que ainda carrega texto branco
de versão com fundo saturado), conferir no screenshot que o texto está legível.

## Método de geração: `use_figma`, não `generate_diagram`

Gerar/atualizar com `use_figma` (guidance `skill://figma/figma-use/SKILL.md` carregada antes),
`figma.createShapeWithText()` e `shapeType` explícito. `generate_diagram` renderiza estilo Mermaid,
não nós nativos `SHAPE_WITH_TEXT`, e não cobre parte do vocabulário: não se usa, nem em rascunho.

Enum completo de `shapeType`: `SQUARE`, `ELLIPSE`, `ROUNDED_RECTANGLE`, `DIAMOND`, `TRIANGLE_UP`,
`TRIANGLE_DOWN`, `PARALLELOGRAM_RIGHT`, `PARALLELOGRAM_LEFT`, `ENG_DATABASE`, `ENG_QUEUE`,
`ENG_FILE`, `ENG_FOLDER`, `TRAPEZOID`, `PREDEFINED_PROCESS`, `SHIELD`, `DOCUMENT_SINGLE`,
`DOCUMENT_MULTIPLE`, `MANUAL_INPUT`, `HEXAGON`, `CHEVRON`, `PENTAGON`, `OCTAGON`, `STAR`, `PLUS`,
`ARROW_LEFT`, `ARROW_RIGHT`, `SUMMING_JUNCTION`, `OR`, `SPEECH_BUBBLE`, `INTERNAL_STORAGE`. Os não
usados na tabela "Formas" ficam disponíveis, sem inventar forma nova.

## Layout: espaçamento e roteamento

- **Direção horizontal.** Eixo principal da esquerda para a direita; ramos de decisão abrem para
  cima/baixo a partir dele. Havendo board de referência, usá-lo como régua de proporção antes de
  posicionar.
- **Moldura externa sem cor de fundo.** Cor só nos nós.
- **Grid fixo e a colisão com a folga.** Cadência alvo: **~400px de passo X e ~250px de passo Y**
  entre centros. Piso de folga **entre bordas**: ~120px horizontal, ~150px vertical. No eixo Y os
  dois colidem (passo 250 com forma de 200 deixa 50): **a folga vence**, passo Y real = altura da
  maior forma da linha + 150. No X, 400 vale como está. Os números são aproximados; medindo o
  board de referência e dando diferente, corrigir o piso, não a cadência.
- **Faixa Y fixa do caminho feliz.** Nunca se desloca para acomodar ramo; todo ramo abre acima ou
  abaixo dela.
- **Lado do ramo por categoria.** Erro/variação de **sistema ou disponibilidade** (navegador
  incompatível, dispositivo offline, recurso desabilitado) abre **acima**; de **dado ou validação**
  (campo inválido, fora do horário, não autorizado) abre **abaixo**. Na dúvida, abaixo, e sinalizar
  a dúvida.
- **Uma coluna por ramo de decisão**, sem convergir cedo demais nem um ramo passar sobre o outro.
- **Conector nunca atravessa nó ou texto de terceiros**: rota ortogonal com cotovelo; preferir
  reposicionar nós a esconder o cruzamento.
- **Rua livre para roteamento lateral**: reservar a faixa por onde o desvio passa antes de
  posicionar a coluna vizinha.
- **Sem conector órfão**: ao remapear, apagar a seta antiga antes de criar a nova.
- **Um label por ponto**: dois textos de conector nunca na mesma posição.
- **Frames não se sobrepõem**: nada de fora cruza a borda de um frame de sub-fluxo, salvo o
  conector de entrada/saída documentado.
- **Tamanho padrão por tipo** (aproximado):

  | Forma | Largura × altura |
  |---|---|
  | `SQUARE` (tela), `OCTAGON` (erro curto) | ~310×200 |
  | `DIAMOND` / `SHIELD` / `PARALLELOGRAM_RIGHT` | ~275×250 |
  | `ELLIPSE` de início | ~620×615 (~2×, para caber título + subtítulo) |
  | `ELLIPSE` de fim e de continuação | ~310×200 |

  Só desviar quando o texto realmente exigir.
- **Nó de início:** título curto ("INÍCIO OFICIAL DO FLUXO") + subtítulo entre aspas com o gatilho
  real em linguagem do usuário (ex.: `"USUÁRIO CLICA NO LINK"`), empilhados, centralizados, em
  negrito. Nunca só "INÍCIO DO FLUXO".
- **Texto nunca invade nem vaza da forma**, resolvido antes de gerar: (a) quebrar linha com `\n`
  nos pontos de leitura; (b) ainda grande, redimensionar a forma, sem encostar na vizinha; (c)
  conteúdo intrinsecamente longo, resumir e mover o detalhe para nota anexa.
- **Revisão por trecho**: depois de mover/rotear um grupo de nós, screenshot daquele trecho antes
  de seguir; revisar só no fim acumula erro difícil de isolar.

**Gate antes de reportar concluído, mesmo sob pressão:** screenshot (`get_screenshot` ou
`get_figjam` do node raiz) em **2-3 recortes com zoom**, não só o geral, procurando: linha cruzando
caixa, texto sobreposto ou vazando, texto ilegível sobre o fundo, conector solto sem origem/destino
óbvios. Critério: **um humano lê o fluxo de cara, sem esforço**. Achou problema? Corrigir e novo
screenshot; nunca reportar concluído com problema visual conhecido.

## Conectores

- Seta simples (`ARROW_LINES`) para transição direta.
- **Cor por desfecho** ao sair de decisão binária (`DIAMOND`, `SHIELD`, `PARALLELOGRAM_RIGHT`):
  **verde** no ramo positivo/sucesso, **vermelho** no negativo/erro, **cinza** em transição
  sequencial sem carga de resultado. Não deixar tudo cinza.
- **Texto no conector** nomeia a condição: "se sim" / "se não", ou o texto específico ("Estava",
  "Não estava").
- Decisão com vários erros específicos: cada erro é um `OCTAGON` separado, todos partindo do mesmo
  nó.
- **Decisão com 3+ desfechos:** `DIAMOND` com pergunta aberta (ex.: "Qual ação do responsável?"),
  cada saída rotulada com o desfecho que a produz; nenhuma saída sem rótulo, nenhum desfecho sem
  destino. Cor só nos ramos claramente de sucesso ou erro; os demais cinza.
- **Retorno global (loop de longa distância)**, ex.: botão "Atualizar" voltando ao início: conector
  **tracejado** e **colorido** (vermelho), **roteado por fora/por baixo da moldura**, nunca por cima
  do caminho feliz. Reservar esse corredor antes de posicionar os nós.
- **Retorno × continuação:** retorno a ponto do **mesmo fluxo** é conector, nunca elipse. A
  `ELLIPSE` branca marca **continuação em outro fluxo ou board**. Elipse "RETORNA A…" dentro do
  mesmo fluxo é desvio de forma (o caminho tem saída) e pesa como o item de loop de retorno do
  checklist.

## Nomenclatura de nó de tela: `View:` × `Tela:`

As duas coexistem de propósito:

- **`View: [Nome].[subview] (enum ESTADO)`**: nó do **caminho feliz** que tem estado/enum
  correspondente no código (ex.: "View: FORM.dados (enum USER_DATA)").
- **`Tela: [nome] — variante de erro`**: nó de **erro/exceção** que navega para tela própria,
  descrevendo o problema (ex.: "Tela: NOT_FOUND (token inválido) — variante de erro").

Nunca misturar as duas para o mesmo tipo de nó no mesmo fluxo.

## Nomenclatura de erro

**"ERRO #NN - descrição curta (detalhe se necessário)"**, ex.: "ERRO #12 - URL errada (URL quebrada
que não leva a lugar nenhum)". Números sequenciais e **reaproveitados entre fluxos** quando o mesmo
erro se aplica: antes de criar número novo, procurar o erro nos outros fluxos do board.

## Padrões de modelagem: casos específicos

### 1. Saída para múltiplos destinos: uma forma por destino

Nunca listar destinos numa forma só. Uma `ELLIPSE` branca por fluxo de destino, cada uma com seu
próprio conector de origem.

Errado: "SAI DO FLUXO A1 — continua em B-Agendamento, F-Erros ou A2-Erros".
Certo: três formas, "SAI DO FLUXO A1 — Continua em Fluxo B-Agendamento", idem para F-Erros e
A2-Erros.

**Saída para fora do produto** (link externo): sem forma nova; reaproveitar a `ELLIPSE` branca de
continuação com o texto "REDIRECIONAMENTO: Link externo — [descrição]". `ELLIPSE` **preta** = fim
real; `ELLIPSE` **branca** = continuação (interna ou externa, o texto diz qual).

### 2. Tela com conteúdo variável: base separada da variação

A `SQUARE` leva só o conteúdo-base; cada variação condicional vira uma `PREDEFINED_PROCESS`
própria ligada a ela.

Errado: "View: FORM.dados (enum USER_DATA). Campos vêm de form.fields; CTA configurável; termos
exibidos só se settings.privacyRequired".
Certo: `SQUARE` "View: FORM.dados (enum USER_DATA). Conteúdo: formulário dinâmico (form.fields), CTA
configurável"; `PREDEFINED_PROCESS` "Variação: todos os tipos de campo"; `PREDEFINED_PROCESS`
"Variação: se settings.privacyRequired, exibir aceite de termos".

### 3. Erro inline (mesma tela): `OCTAGON` de feedback

Erro que aparece na mesma tela (validação de campo) é um `OCTAGON` de texto genérico, ex.:
"Feedback inline, erro no campo", **sem número** (não é erro catalogado entre fluxos).
**Posição:** mesma coluna, diretamente abaixo da decisão que o originou.

### 4. Erro que navega para outra tela: variante vermelha

Continua `SQUARE`, nomeada "Tela: [nome] — variante de erro" e colorida **`Light Red`**, não na cor
de papel que teria: semanticamente ela faz o papel de erro. `OCTAGON` Light Red = erro que não
navega; `SQUARE` Light Red = erro que navega.

### 5. Mesma função, duas checagens em sequência

Quando uma função faz mais de uma checagem na mesma execução (ex.: `loadSession()` verifica se o
navegador é webview e, passando, chama `SessionService.get(...)`), não modelar como dois fluxos nem
criar nota cruzada. Repetir o **mesmo título de nó** (`SHIELD`) em cada ponto, no mesmo fluxo:

> Nó 1: "CHECAGEM DE SISTEMA: loadSession() — Navegador é webview in-app?"
> [ramos resolvidos]
> Nó 2: "CHECAGEM DE SISTEMA: loadSession() — continua e chama SessionService.get(...)"

O título repetido sinaliza que são momentos da mesma execução; sem ele, o risco é modelar dois
fluxos desconectados e perder uma condicional real do código.
