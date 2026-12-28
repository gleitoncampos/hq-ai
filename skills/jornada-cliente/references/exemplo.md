# Exemplo de formato (ilustrativo)

Mostra o **formato** esperado — perspectivas separadas, pontos de encontro marcados, fonte e
confiança em cada passo. Não é dado real. Operação hipotética: pedido aprovado → atendimento na
sessão → formalização → conclusão da operação dentro do produto.

## Perspectiva: usuário final

1. **Recebe convite para a sessão** — canal de entrada (SMS, e-mail, app do cliente).
   _Fonte: [preencher]. Confiança: [confirmado tecnicamente / relatado pelo cliente]._
2. **Entra na sessão** — link direto ou componente embutido no sistema do cliente.
   _Ponto de encontro com "operador"._

## Perspectiva: operador

1. **Recebe a fila/sessão** — o que vê antes de atender (dados do pedido, histórico).
2. **Conduz o atendimento** — checklist seguido durante a sessão.
   _Ponto de encontro com "usuário final"._
3. **Registra o resultado** — como o desfecho é classificado.

## Perspectiva: gestor

1. **Acompanha a fila/operação** — supervisão de sessões em andamento ou concluídas.

## Contexto separado (fora do produto)

- **Antes:** análise e aprovação do pedido — o que leva o usuário à sessão.
  _Confiança: relatado pelo cliente (teto para tudo que é externo ao produto)._
- **Depois:** formalização/conclusão do pedido, quando não acontece dentro do produto.

## Como usar

Substituir cada passo pelo que for descoberto (spec, payload, conversa, log) e preencher fonte +
confiança. Perspectiva inexistente para o cliente (ex.: gestor = operador): omitir a seção.
