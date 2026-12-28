# Campo sem dado — os casos proibidos, um a um

**Nunca** um valor plausível. Preencher por inferência não é aproximação, é fabricação — e o
registro é arquivo de **continuidade**: o que estiver escrito nele é lido como fato pela próxima
sessão, por outro agente e pelo usuário, sem ninguém saber que foi estimado. Dado inventado aqui
não é um campo errado, é uma premissa errada circulando por semanas.

Casos proibidos nominalmente:

- **Janela de horário e duração em minutos** — se ninguém cronometrou, não existe. Nunca derivar
  de "parecia demorado", da quantidade de atividades nem da ordem cronológica.
- **Quais agentes participaram** — listar só quem foi efetivamente acionado naquela rodada. Não
  presumir que o agente de sempre entrou; quando um agente esperado não participou, dizer isso
  explicitamente.
- **Contagem** (ocorrências, arquivos, repositórios, épicos, tarefas, atividades) — só o número
  que está escrito no relatório recebido ou no artefato entregue.
- **Numeração** de decisão, achado ou pendência — conferir na fonte (dossiê, documento do
  projeto) antes de citar; não continuar a sequência de cabeça.
- **Conclusão ou veredito de achado** — nunca reescrever o sentido. Registrar "X foi liberado"
  quando o relatório disse que X continua bloqueado é inverter o achado, e é o tipo de erro que
  ninguém confere depois.

## Resumo de resultado se copia, não se reconstitui

`Complexidade percebida` e `Observação livre` saem do **relatório do agente ou do artefato
entregue** — não da memória do que passou na sessão. Antes de escrever qualquer número ou
afirmação, o teste é um só: **consigo apontar de onde esse valor veio?** Se a resposta não for uma
linha de relatório, um arquivo entregue ou um pacote de fechamento, o campo recebe placeholder —
não a melhor lembrança disponível.

Dado que falta no relatório se registra como lacuna (`NÃO REPORTADO`), para quem sabe do assunto
completar depois. Entrada com furo declarado é utilizável; entrada com furo preenchido, não.

## Tamanho a priori nunca se reconstrói

`Tamanho estimado (a priori)` e `Complexidade percebida (pós-tarefa)` medem coisas diferentes e
uma não substitui a outra. A primeira é o tamanho esperado pelo escopo recebido, o mais perto
possível do início — antes de saber o custo real. A segunda é a leitura de dificuldade depois de
executar (pode subir numa tarefa "pequena" que deu trabalho — retrabalho, ambiguidade, bug de
ferramenta). Preencher as duas, sempre. Sem noção do tamanho esperado no início, o campo a priori
recebe `NÃO REGISTRADO A PRIORI` — nunca reconstruído a partir do custo real. Reconstruir tamanho a
partir do resultado é fabricação retroativa: contamina qualquer média futura sobre esse campo.
