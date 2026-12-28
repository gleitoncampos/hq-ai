# Modo Feedbacks — erro, sucesso, vazio, carregando, não encontrado

**Passo 0 — sempre perguntar quais estados se aplicam**: nunca presumir que os 5 estados padrão (erro, sucesso, vazio, não encontrado, carregando) valem todos. Perguntar quais fazem sentido antes de gerar qualquer coisa — um botão de envio pode só precisar de sucesso/erro via toast; uma tabela pode precisar de vazio/carregando/não encontrado, sem sucesso/erro.

**Passo 1 — identificar o tipo de pedido**:

- **Entrada A — componente indicado diretamente** (ex.: "gera os estados desse card"): duplicar o componente uma vez por estado confirmado no Passo 0 e ajustar cada cópia ao estado (conteúdo, ícone, texto, cor semântica pelo token de estado — nunca hex solto). Cada cópia é uma variação lado a lado da mesma peça, não um fluxo narrado.
- **Entrada B — frase de fluxo** (ex.: "Botão Enviar deve apresentar feedback em toast de sucesso ou falha"):
  1. Identificar o componente do DS que representa o feedback (ex.: Toast), não o elemento que dispara a ação (o botão normalmente não muda de estado, só dispara o feedback).
  2. Localizar esse componente no arquivo do DS — ambiguidade de variante: parar e perguntar.
  3. Criar uma instância por estado citado (ex.: sucesso e falha), usando as variantes reais do componente.

Pedido que mistura as duas entradas (aponta um componente E descreve um fluxo): tratar como Entrada B, usando o componente apontado como contexto/gatilho, não como o elemento a duplicar.

**Passo 2 — rótulo de cada cópia**: fornecer só o **texto semântico do estado** ("Erro", "Sucesso", "Vazio", "Carregando", "Não encontrado"). Qual badge usar e onde posicionar é da etapa de organização do board.
