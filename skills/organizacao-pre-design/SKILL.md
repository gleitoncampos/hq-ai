---
name: organizacao-pre-design
description: Use quando pedirem para organizar prints AS-IS já capturados, montar o handoff a partir das capturas, criar um índice das telas já capturadas ou arrumar screenshots numa ferramenta visual de design — o material de entrada é um lote de screenshots já capturado e nomeado de forma consistente. NÃO use para decidir quais estados capturar ou como capturá-los (isso é `documentacao-visual-as-is`), para tomar decisão de design em cima do material nem para alterar o conteúdo das capturas.
---

# Organização Pré-Design de Documentação AS-IS

Transformar screenshots AS-IS **já capturados e já nomeados** em material navegável por humano,
dentro de uma ferramenta visual. Entra depois da captura (skill `documentacao-visual-as-is`) e
antes de qualquer decisão de redesign — **não** cobre nem uma nem outra.

## Princípio central: organizar ≠ desenhar

Quem organiza é **curador do material, não designer dele**.

- Não altere, não corrija, não embeleze o conteúdo das capturas.
- Notou algo estranho no material (inconsistência visual, bug aparente, nomenclatura esquisita na
  origem)? **Documente em observação de texto — nunca "conserte" a peça.**
- A estrutura em si (cabeçalho, coluna, agrupamento) pode e deve ter cuidado visual: isso é
  curadoria de informação, não redesenho do conteúdo.

## Duas visões complementares — uma não substitui a outra

| Visão | Para quem | Prioriza | Estrutura em |
|---|---|---|---|
| **Handoff Detalhado** | quem vai reconstruir tela por tela | contexto completo de cada tela: todas as variações e feedbacks juntos | `references/estrutura-handoff.md` |
| **Índice / Arquivo Morto** | quem revisa, audita, ou pergunta "isso já foi capturado?" | densidade e escaneabilidade: uma linha por tela | `references/estrutura-indice.md` |

Existindo os dois públicos, construa as duas, lado a lado. A segunda **duplica as imagens** da
primeira — nunca move, nunca recaptura.

## Regra de ouro dos cabeçalhos

**Só crie o cabeçalho de uma categoria se ela tiver conteúdo naquela tela.** Cabeçalho vazio "para
manter o padrão visual" engana quem navega: faz parecer que falta capturar algo que não existe.

As três categorias dentro de uma tela são **Base** (o estado padrão), **Variação** (muda conteúdo ou
configuração, não o propósito) e **Feedback/estado especial** (resposta a uma ação: erro,
confirmação, sucesso). Casos que não encaixam limpo — nenhuma captura oficialmente "Base", ou duas
capturas quase idênticas: `references/regras-de-caso.md`.

## Nomenclatura legível para humano — vale nas duas visões

- Todo **código técnico** (variável, enum, identificador do sistema) que apareça em cabeçalho de
  tela vira **rótulo em linguagem natural do produto**.
- **Fonte do rótulo:** a nomenclatura já estabelecida em outro documento do mesmo projeto
  (especificação, glossário, termo já aprovado) **antes** de inventar termo novo. Consistência entre
  documentos vale mais que elegância isolada.
- O nível de agrupamento superior **pode** manter o código técnico, por rastreabilidade; a tradução
  é obrigatória **no nível de tela/estado**, que é o que as pessoas leem.

## Ambiguidade se registra, nunca se silencia

Regra de bucket ou de nomenclatura que não se aplique limpo a um caso real: resolver por **fallback
explícito**, deixar registrado que **foi** fallback, e pedir confirmação a quem tem mais contexto de
produto — nunca aplicar e seguir como se fosse óbvio. Vale durante a organização e no relatório
final.

## Limitação de ferramenta — ter plano B

Ferramenta de design pode estourar o limite de resposta ao consultar a estrutura de uma página muito
grande de uma vez. Plano B: reconstruir a hierarquia por **consultas segmentadas** (por
região/coordenada, não a árvore inteira) e confirmar com captura intermediária, em vez de travar.
