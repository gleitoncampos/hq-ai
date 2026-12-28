---
name: jornada-cliente
description: >-
  Use quando chegar informação nova sobre como um cliente opera o produto — spec técnica, conversa
  com o time de atendimento ou com o cliente, payload ou API em uso, checklist de implantação — e
  for preciso mapear ou atualizar a jornada operacional dele. Também quando perguntarem o que o
  usuário final, o operador ou o gestor fazem em cada passo, se um passo está confirmado
  tecnicamente ou só relatado, ou quem uma mudança no produto vai afetar. NÃO use para expansão e
  crescimento da conta (`ciclo-vida-cliente`), auditoria contra baseline, SOP ou roteiro de
  atendimento pronto, nem journey map de marketing.
---

# Jornada operacional do cliente

## Gatilho

Material novo que revele ou atualize o fluxo operacional de um cliente específico no produto: spec
técnica, payload/API em uso, conversa com atendimento ou com o cliente, checklist de implantação,
documento de integração. Quem usa cola ou anexa o material e pede para mapear ou atualizar a jornada.

## Regras

- **Jornada ≠ ciclo de vida.** Mapear o fluxo de UMA operação do cliente dentro do produto, do
  momento em que toca o produto até o fim daquela operação. Crescimento de volume ou expansão para
  outras áreas é ciclo de vida (`ciclo-vida-cliente`).
- O que acontece antes e depois da passagem pelo produto entra só como **contexto separado**, nunca
  como corpo da narrativa — nem sempre há visibilidade sobre esses trechos.
- Um cliente pode ter mais de uma jornada (operações com caminhos diferentes). Nunca forçar um
  trilho único.
- **Modo passivo.** Trabalhar só sobre o que foi colado/anexado na conversa. Não buscar dado em
  sistema (logs, console de API, hooks) por conta própria.
- **Sem memória própria.** A jornada não sobrevive à conversa se não for salva fora dela. Se não
  estiver óbvio onde salvar, perguntar antes de dar o trabalho por concluído.
- **Estrutura por perspectiva de acesso:** usuário final, operador, gestor e outras conforme o
  cliente (ex.: dono da conta, terceirizado). Marcar os pontos de encontro entre perspectivas (ex.:
  a sessão em si cruza usuário final e operador).
- **Sem espinha cronológica fixa.** A ordem dos passos emerge do que for descoberto para aquele
  cliente/operação.
- **Cada passo carrega fonte + categoria de confiança, sem exceção.** São duas categorias
  estruturalmente diferentes, não uma escala única:
  - **Dentro do produto:** valida por evidência técnica — log, hook, endpoint consumido, payload,
    webhook configurado. Pode chegar a "confirmado tecnicamente".
  - **Fora do produto** (antes/depois da operação): o teto é "relatado pelo cliente". Nunca vira
    confirmação técnica; basta estar marcado como tal.
- **Esqueleto de temas** a tentar cobrir (mapa do que perguntar/buscar, não ordem da narrativa):
  ver `references/esqueleto.md`.
- Ligação marco→hook é desejável quando existir, não obrigatória — log ou endpoint consumido também
  valem como evidência.
- **Nunca incluir dado pessoal do usuário final** (documento, telefone, e-mail etc.) — só estrutura
  de negócio e evidência técnica de uso.

## Por que fonte + confiança importa

Informação sobre uso do produto chega fragmentada (atendimento, specs, logs). Mapeamento que mistura
suposição com fato sem indicar origem perde a confiança e morre. Marcar fonte e confiança em cada
passo é o que torna a jornada usável. Forçar trecho externo para "confirmado" é inventar certeza que
não existe.

## Escopo

- Só **mapear** a jornada com rastreabilidade de fonte.
- **Fora de escopo:** auditoria de consistência contra baseline, geração de SOP/checklist/roteiro de
  atendimento, manual de boas práticas por configuração, diagrama visual. Dependem de um mapeamento
  rastreável já sólido. O formato por perspectiva já se presta a raias (swimlane) se um dia houver
  diagrama.

## Formato de saída

Uma seção por perspectiva, passos numerados, cada um com fonte e confiança, pontos de encontro
marcados, e uma seção "Contexto separado (fora do produto)". Exemplo de formato:
`references/exemplo.md`.
