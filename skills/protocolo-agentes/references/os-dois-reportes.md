# O reporte — o que vai em cada pacote

O `SKILL.md` traz a regra: só o chefe de domínio entrega; o apoio devolve a quem chamou e o chefe
consolida num pacote só. Aqui ficam o conteúdo de cada pacote e a lista fechada de isentos.

## howard-the-duck (custo)

Ao concluir, ou se parar por limite: o que foi feito, tipo de tarefa, **tamanho estimado a priori**
(o que foi pedido no início — sem essa noção, dizer que não tem, **nunca reconstruir a partir do
resultado**), turnos aproximados, se parou por limite, e complexidade percebida depois de executar.
Alimenta o registro de custo daquele assunto (skill `registro-custo`). O pacote nunca se pula; gravar
depende de o projeto declarar a pasta do registro — sem ela, o howard-the-duck devolve
`REGISTRO NÃO DECLARADO` e o chefe leva ao humano. Tarefa com
subalternos: o chefe consolida o custo de todos numa entrada só.

## legion (status)

**Em pasta de projeto que ele mantém, o pacote é o diário da sessão**: anota-se durante o trabalho
e, ao encerrar, manda-se só o caminho — `references/diario-da-sessao.md`. Os campos abaixo são o
que o diário precisa ter até lá; sem diário, vão no próprio pacote.

Ao concluir, **uma vez**: o que foi feito, arquivos e artefatos tocados, o que ficou pendente, o
que precisa de decisão humana — e mais quatro, sempre:

- **o que o humano decidiu, literal** — a frase entre aspas, com a data e a pergunta que ela
  respondeu; paráfrase é perda de dado;
- **o que o humano respondeu**, mesmo quando não mudou o rumo;
- **as tarefas que fecharam** na rodada, cada uma com o que prova o fechamento;
- **os arquivos criados ou descartados ao lado da nota** — nome, até 3 linhas do conteúdo e a data
  em que nasceu.

⚠️ **O chefe reporta o fato, nunca o enquadramento**: o filtro do que vira registro é do
legion. **Campo sem dado nunca se preenche por inferência:** vira `NÃO REPORTADO`. O
chefe reescreve no próprio pacote o que cada subalterno devolveu — o que não sobe não chega ao
registro.

## A lista fechada de quem não deve reporte

**Estrutural, por papel:** apoio não reporta — devolve o relatório no retorno a quem o chamou. O
sinal mecânico de chefe é **`papel: chefe`** no frontmatter; apoio ou não despacha, ou tem lista
curta com a aresta exata do papel (ex.: modok → howard-the-duck).

**Nomeada, por agente:**

| Quem | Custo | Status | Por quê |
|---|---|---|---|
| howard-the-duck | não deve | não deve | é nele que o custo chega |
| legion | não deve | não deve | é nele que o status chega |
| stan-lee | não deve | só fora do próprio projeto de manutenção, onde escreve o próprio registro | — |
| modok | entrega, não reporta — o pacote ao howard-the-duck **é** a tarefa | uma linha de confirmação a quem acionou | — |
| phil-coulson, miss-minutes | não deve | não deve | agentes de painel: o andamento aparece na tela |
| instância verificadora despachada por um chefe (revisão de plano ou de tarefa) | não deve | não deve | é parte da tarefa do chefe que a despachou, que reporta |
| tarefa vinda de painel automatizado | não gera | não gera | a isenção é da **origem**, vale para quem a executar |

O consumo dos isentos nomeados chega pelo pacote do modok, no fechamento da sessão:
muda o mensageiro, não a existência do número.

⚠️ **Isenção se declara no arquivo do próprio agente; esta tabela é o espelho, não uma segunda
fonte.** Agente cujo arquivo não declara isenção deve os dois reportes. Divergência entre os dois é
achado de manutenção, nunca licença para presumir isenção. Não deduza isenção por semelhança de
papel nem por ausência de menção.

## Fechamento de sessão: o modok

Vale para todo chefe que fecha sessão de projeto com análise de custo. Medir é da
`medir-consumo`; registrar, da `registro-custo`.

1. **Acione o modok antes de encerrar, com três dados no prompt:** o identificador desta
   sessão; o local dos registros dela (a pasta dos transcripts); e o nome do registro de custo do assunto — nunca deduzido
   da pasta. O identificador costuma estar no seu próprio contexto: extraia, não pesquise. Ele não
   descobre nenhum dos três sozinho, por desenho.
2. **Recado de reconciliação** (número já registrado, subagente medido à parte) vai no mesmo
   prompt, identificado como recado para o howard-the-duck.
3. **O modok entrega ao howard-the-duck ele mesmo.** A você volta uma linha de confirmação.
4. **Sem a confirmação**, encaminhe o pacote ao howard-the-duck exatamente como veio, com o nome do
   registro, e reporte a falha ao humano. Sem pacote nas mãos, diga isso: o número se recupera por
   reconciliação retroativa sobre o mesmo identificador de sessão.
