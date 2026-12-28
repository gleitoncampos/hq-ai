---
name: registro-custo
description: >-
  Use sempre que precisar registrar a conclusão de uma tarefa de qualquer agente, um print de
  tarefas concluídas em background, ou um pacote de fechamento de sessão (tokens brutos,
  ponderados, atividades por agente) no registro de consumo de um assunto — um arquivo por
  assunto, append-only. NÃO use para julgamento de custo/benefício, veredito de alocação,
  estimativa antes da execução ou sinalização de consumo desproporcional: isso é do
  howard-the-duck.
---
# Registro de custo — log de consumo por assunto

## Onde salvar

`<pasta-de-registro>/<assunto>.md`, onde `<pasta-de-registro>` é a pasta de registro de custo
configurada pelo usuário e `<assunto>` é o projeto ou frente de trabalho a que o custo pertence.
Caminho fixo: quem registra não precisa descobrir onde fica o alvo.

- **Um arquivo por assunto.** Misturar custo de assuntos diferentes num arquivo só é proibido:
  torna média e reconciliação por assunto impossíveis. Medição automática de operação (ex.: um
  CSV de painel) não entra aqui; julgamento de custo-benefício também não.
- **Append-only:** jamais sobrescrever ou apagar entrada.
- **Antes de escrever:** se `<assunto>.md` já existe, é esse o arquivo — nunca criar um segundo.
  Não sabendo com segurança a qual assunto o custo pertence (duas candidatas, tema que atravessa
  dois assuntos), **perguntar**. Nunca registrar em assunto adivinhado, nem abrir arquivo novo só
  para não perguntar.
- **Log fora do lugar** (arquivo genérico/compartilhado, registro dentro da pasta do projeto):
  não apagar nem mesclar automaticamente. Sinalizar ao usuário quais entradas parecem pertencer a
  qual assunto e migrar só após confirmação. Até lá, o arquivo antigo é histórico somente leitura.

## Formato de cada entrada

**Modelo obrigatório: `references/formato-da-entrada.md`** — 11 campos, copiar e preencher, nunca
improvisar campo nem omitir linha. Registrar ao final de **toda** tarefa, não só quando estoura
limite (há campo para isso). Os três campos de dado real ficam `pendente` até chegar print ou
pacote de fechamento.

**`Tamanho (a priori)` ≠ `Complexidade (pós-tarefa)`**: a primeira é o tamanho esperado no início,
a segunda a dificuldade depois de executar — preencher **as duas**. Sem noção do tamanho inicial:
`NÃO REGISTRADO A PRIORI`, **nunca reconstruído a partir do custo real** (contamina a média).

## Campo sem dado fica sem dado — TODOS os campos

Campo sem dado recebe **um destes, e nada mais**: `A FECHAR NO FECHAMENTO` (o dado real vem no
fechamento de sessão) · `NÃO MEDIDO` (nunca foi medido, a informação não existe) · vazio. Dado
que faltou no relatório recebido: `NÃO REPORTADO`. **Nunca um valor plausível** — inferência aqui
é fabricação, e o arquivo é de continuidade.

Proibido nominalmente: **horário e duração** não cronometrados · **quais agentes participaram**
(só quem foi acionado) · **contagem** que não esteja escrita no relatório · **numeração** de
decisão/achado sem conferir na fonte · **conclusão ou veredito** reescrito com outro sentido.
Detalhe de cada caso: `references/campo-sem-dado.md`.

`Complexidade percebida` e `Observação livre` **saem do relatório ou do artefato**, nunca da
memória da sessão. Teste antes de escrever qualquer valor: **de onde ele veio?** Não sendo linha
de relatório, arquivo entregue ou pacote de fechamento, recebe placeholder.

## Fase de coleta

Sem número fixo para encerrá-la, e **por assunto**, não estado global: reavaliar a cada registro
se já há base suficiente e diversa naquele arquivo. Concluindo que sim, avisar **antes** de dar
estimativa quantitativa; até lá, só qualitativa e sinalizada como tal.

- Média de uma combinação agente × tipo × tamanho exige **pelo menos 5-10 entradas comparáveis**
  daquela combinação. Abaixo disso, declarar a média indisponível — nunca estimar em amostra
  pequena.
- Os campos `Tipo` e `Tamanho` existem para viabilizar essa projeção; por isso o reporte
  por-tarefa não é substituído só pelo fechamento agregado de sessão enquanto a base não existir.
  Suspender o reporte por-tarefa é alterar esta skill: o howard-the-duck reporta que a base ficou
  pronta, a decisão é do humano responsável.
- **Mudança de formato:** marcar com **uma única seção divisória** inserida por append (data e
  motivo). Histórico anterior **nunca é recategorizado** — preencher campo novo em entrada antiga
  de cabeça é fabricação retroativa. Só entradas após a divisória contam para a base.

## Dado real que chega depois

- **Print de tarefas concluídas** — casar com a entrada existente e preencher só os três campos
  reais, sem tocar no resto; sem correspondência, criar entrada nova declarando que nasceu do
  print; ambiguidade real **não se adivinha** — listar as candidatas.
- **Pacote de fechamento de sessão** (ex.: via `medir-consumo`, do modok) — entrada
  normal, mesmo formato, com `Fonte do dado real: fechamento de sessão`. O que não deu para
  extrair vai na `Observação livre`, nunca inventado.

Passo a passo: `references/dado-real-que-chega-depois.md`.
