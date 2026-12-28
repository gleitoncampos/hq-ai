# Release note interno — molde

Público: time interno (comercial, CS, suporte, produto, dev). Pode citar stack, provedor e decisão
de arquitetura. Vive no documento de release notes da wiki.

## Estrutura

```
<emoji> <Categoria>: <o que mudou, em uma linha>

Data de Lançamento: DD/MM/AAAA

O que mudou:
<parágrafo único: a decisão tomada, o porquê dela, e o que acontece com o que existia antes>

🛠️ O que há de novo?
<Item 1 em negrito>: <o que passa a acontecer, e o efeito percebido pelo usuário>
<Item 2 em negrito>: <idem>
<Item 3 em negrito>: <idem — inclua sempre o comportamento em caso de falha>
```

- **Categoria** no título: "Melhoria de Infraestrutura", "Nova funcionalidade", "Correção",
  "Mudança de comportamento". O emoji acompanha a categoria e se mantém entre releases.
- **Data de lançamento é obrigatória** e é a data real de produção, não a do texto.
- **"O que mudou" é um parágrafo, não uma lista.** É onde entra a comparação com o estado anterior
  e o motivo da escolha — inclusive o critério, quando houve avaliação entre alternativas.
- **"O que há de novo" é lista de itens nomeados.** Cada item abre com o nome da capacidade em
  negrito e termina no efeito prático.
- **Último item cobre a falha.** O que acontece quando o caminho novo não responde: fallback,
  tratamento de erro, o que fica registrado para investigação. Release interno sem essa linha
  esconde exatamente o que o suporte vai precisar.
- Fecha com assinatura, sem promessa de próxima entrega.

## Exemplo de referência (resumido)

Título: `🚀 Melhoria de Infraestrutura: Novo provedor de <serviço externo>`.
"O que mudou" explica a troca do provedor principal após avaliação comparativa, e diz que o anterior
**permanece como fallback automático**. Os três itens seguintes são: provedor novo como principal
(sem impacto perceptível), fallback automático com registro do motivo da falha, e tratamento de
falha simultânea dos dois provedores sem derrubar a jornada.

O que esse exemplo ensina: o release interno se escreve do ponto de vista de **quem vai receber o
chamado quando algo falhar** — não do ponto de vista de quem entregou.
