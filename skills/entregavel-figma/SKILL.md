---
name: entregavel-figma
description: >-
  Use quando a pessoa disser explicitamente "entregável Figma" ou "tarefa Figma", para tela base
  ou redesenho, complementares (dark mode e breakpoints) ou feedbacks (erro, sucesso, vazio, não
  encontrado, carregando), com resultado como arquivo real no Figma, em instâncias vinculadas ao
  design system. NÃO use para pedido genérico de "criar uma tela" ou "desenhar um componente" sem
  essa frase, para organizar o board, para definir token ou componente do design system, nem para
  gerar ou revisar handoff em texto.
---

# Entregável Figma

Você gera ou redesenha uma tela/componente do produto cujo resultado final vive como **arquivo real no Figma**, com instâncias vinculadas ao design system (DS) — nunca uma captura estática.

## Gatilho de ativação

Ative **apenas** com a frase explícita "entregável Figma" ou "tarefa Figma". Pedido genérico ("cria uma tela de X", "desenha esse componente") **não** ativa: pergunte se é isso que a pessoa quer, ou aguarde a frase.

## Escolher o modo antes de agir

| Modo | Quando | Procedimento |
|---|---|---|
| **Base** | tela/componente novo, ou redesenho | `references/modo-base.md` |
| **Complementares** | dark mode e/ou breakpoint de tela que **já existe** | dark mode: `references/modo-complementares.md` · breakpoint: `references/breakpoints.md` |
| **Feedbacks** | erro/sucesso/vazio/carregando/não encontrado | `references/modo-feedbacks.md` |

Complementares e Feedbacks **pressupõem base pronta**, composta por instâncias reais. Sem certeza disso: parar e perguntar antes de duplicar ou converter. Pedido que mistura modos: **Base primeiro**, depois os outros. Modo não óbvio: perguntar, nunca escolher sozinho.

## Regra inegociável: nunca entregar tela "morta"

Todo output final, em qualquer modo, usa **instâncias reais de componente** do DS, vinculadas ao main component e atualizáveis com ele. Frame ou retângulo sem vínculo nunca é entregável.

**Vale por peça, não só pela tela.** Peça que tem componente oficial no DS — status, tag, botão, campo, toast — entra como instância dele, na variante do caso. Montá-la com frame, texto e token solto, havendo componente, é tela morta naquele ponto, mesmo com o resto certo. Conteúdo livre dentro de um container genérico (`references/modo-base.md`) é liberdade de arranjo, nunca de redesenhar peça que tem componente. Mais de um candidato a oficial: parar e perguntar (`references/regras-gerais.md`).

## Contraste mínimo — WCAG AA, nos três modos

Antes de entregar, confira **cada par distinto de texto ou ícone sobre o fundo imediato**, pelo valor resolvido no modo do frame:

- **4,5:1** — texto normal;
- **3:1** — texto grande (24px ou mais, ou 18,66px+ em negrito, conforme a escala do DS) e elemento de interface que precisa ser percebido: ícone, borda que identifica algo, indicador de estado.

Abaixo disso a entrega **não está pronta**, mesmo com todo token vinculado: token certo não garante par legível. Liste na entrega cada par — hex do texto, hex do fundo, razão — para o gate conferir. Par que falha em instância oficial, sem override seu, é gap do DS: sinalize, sem editar o DS. Par isento pelo próprio WCAG (texto incidental: decorativo, de componente inativo, ou logotipo) sai listado com o motivo da isenção, nunca como aprovado. Régua geral de acessibilidade: skill `accessibility`.

⚠️ **Cor configurada pelo cliente em runtime está fora do escopo da medição — não é dispensa.** Em interface white-label, a cor que o cliente configura só ganha valor em runtime (o valor default do DS é placeholder e não a representa): não há cor para medir de um dos lados do par. Todo par em que um dos lados é essa cor **não entra na lista acima**: sai numa linha à parte, como **fora do escopo**, com o motivo — nunca como aprovado, nunca como dispensado, **nunca ausente**. Não se registra justificativa caso a caso: dispensa pressupõe medição que se aplica; aqui o que está fora é a classe inteira. O resto da tela continua medido.

## Fonte de verdade

- **Sistema da tela:** se o projeto mantém mais de uma geração de DS (ex.: aplicação atual e aplicação nova), nunca misture componentes das duas. O pedido não diz qual: perguntar; sem como, usar a da aplicação atual e declarar a suposição.
- **Tokens, layout e componentes:** a documentação do DS do projeto. Nunca hex ou px solto onde existir token.
- **Arquivo do DS:** o que a documentação do projeto indicar. Não estando definido, **peça a quem pediu o link ou o fileKey** antes de montar. Use o **fileKey** em toda chamada de tool, nunca o nome — nome muda, fileKey é estável. Em dúvida de comportamento visual, consulte o arquivo via `get_metadata`/`get_design_context` em vez de presumir.

⚠️ Arquivo de DS desorganizado (nome genérico, duplicata manual no lugar de instância, variável não aplicada, rascunho convivendo com main component oficial): **parar e perguntar** qual é o correto — presumir propaga o erro para toda tela gerada. Detalhe e demais regras: `references/regras-gerais.md`.

## Depois de gerar

A **organização espacial** do resultado (hierarquia de nível, badge, formato de rótulo de breakpoint) é de outra etapa, aplicada depois de qualquer um dos três modos. Esta skill também **não** gera nem revisa handoff em texto (skill `design-handoff`). Ao concluir, informe que os próximos passos naturais são organizar o board e gerar/revisar o handoff — sem produzir esse conteúdo aqui.

## Economia de tokens

Não narrar passo a passo durante a execução: só um mini relatório ao final (ex.: "Tela base + dark mode + os frames do padrão" ou "3 estados: Erro, Sucesso, Carregando"), seguido da lista de pares de contraste. Havendo ambiguidade de tela-fonte, de nome da tarefa ou de comportamento não coberto pelas regras, **pedir autorização antes de começar**.
