# Processo assíncrono — fila, job, callback, webhook, integração com terceiro

A anatomia entrada · sucesso · falha · abandono descreve jornada de pessoa. Em processo de
servidor o que importa é a máquina de estados: mapeie-a antes de escolher evento.

## 1. Máquina de estados primeiro

Tabela lida do código (status persistidos, handlers de callback, caminhos de erro e de
timeout), nunca só do pedido: quem pede pode apresentar estado não terminal como "caminho".

| estado | transição (o que leva a ele) | terminal? | pode repetir? | quem causa (nós · terceiro · pessoa) |
|---|---|---|---|---|

Entra no `PLANO-TRACKING.md`, na seção "Máquina de estados". Máquina lida só do código, sem
confirmação de quem mantém o serviço, leva a marca `não confirmada`; evento de backend dela
não passa a `aprovado` antes disso.

## 2. Um evento por transição que importa, inclusive a não terminal

Estado depois do qual o processo ainda pode mudar (timeout que ainda pode receber resultado)
vira evento próprio, nunca propriedade de status do desfecho final. Achatar faz o mesmo
processo gerar dois desfechos que se sobrepõem na contagem, ou o tardio sumir.

## 3. Marcador de reentrada

Desfecho que chega depois de outro desfecho do mesmo processo leva propriedade booleana
`after_<estado anterior>` (ex.: `after_timeout`). Sem ela, sucesso tardio e sucesso no prazo
ficam indistinguíveis.

## 4. Duração na fonte

A decisão 6 põe a duração real no backend; aqui está a mecânica. O backend grava o horário de
início no registro do processo, em campo que nenhuma outra transição reescreve (nunca
`updated_at`), e envia `duration_ms` em todo evento de desfecho, medido desde o início
original, inclusive no tardio. Intervalo entre eventos no funil não mede processo de servidor.

## 5. De quem é a falha

`origin` em lista fechada separa falha do terceiro de falha nossa (ex.: erro nosso ao
processar o retorno). `failure_reason` é enum, nunca texto livre. Misturar as duas contamina a
métrica do terceiro.

## 6. Chave de correlação

O id do job do terceiro vai em todos os eventos do processo, além do id do negócio.

## 7. Duplicado e fora de estado

Retorno duplicado, fora de ordem ou reprocessado do mesmo processo: declare no plano se vira
evento, propriedade ou fica de fora, com o motivo. Sem declaração é contagem dupla silenciosa.

## Exemplo — análise assíncrona por terceiro, com callback

**Antes:** `analysis_sent`, `analysis_completed`, `analysis_failed`; o timeout entra como
propriedade `callback_status` e o resultado tardio some ou soma ao sucesso do prazo.

**Depois:** `analysis_dispatched`; `analysis_completed` (`after_timeout`); `analysis_timed_out`
(não terminal); `analysis_failed` (`origin`, `failure_reason`). Os de desfecho levam `duration_ms` desde o
envio original; todos levam o id do job.
