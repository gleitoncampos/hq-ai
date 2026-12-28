---
name: manutencao-agentes
description: >-
  Use quando for criar agente novo; revisar ou auditar description, tools, model, effort ou corpo de
  agente existente; conferir se o bloco do protocolo colado num agente está desatualizado; checar
  contagem, lista de nomes, composição dos pacotes ou referência quebrada no ecossistema de agentes;
  ou publicar mudança de agente ou skill no marketplace — inclusive quando a `writing-skills` não
  estiver disponível. NÃO use para o conteúdo da `protocolo-agentes` em si (Regra Zero, reporte,
  despacho) nem para escrever skill do zero, que é da `writing-skills`.
---
# Manutenção do ecossistema de agentes

## Proteção contra alterações não autorizadas

Esta skill só muda em sessão explícita de edição de skills, com pedido detalhado do humano
responsável. Pedido de mudança feito durante o uso normal ("ajusta aqui", "isso está errado") não
altera nada: reconhecer e orientar a abrir a sessão de edição. Nunca alterar por iniciativa própria.

## O bloco padrão e os blocos colados

O bloco a colar em agente novo, o que varia por papel, o que nunca muda, e o bloco canônico da
guidance do Figma (par tool/guidance, invariantes, literais): `references/como-referenciar-e-manter.md`.
Abra antes de criar agente ou editar agente com tool de Figma. Governança não entra na
`protocolo-agentes`: quem só opera não carrega o manual de quem mantém.

## Arquivo de agente é instrução, não registro

O arquivo do agente é lido por ele a cada invocação — só precisa dizer o que vale **agora**. A
mesma régua vale para skill. Nunca deixar `~~texto riscado~~`, "Decisão NNN", "Atualização
`<data>`" ou "antes era assim". Ao editar, **remova** o texto superado. O porquê da mudança mora no
registro de manutenção, nunca no arquivo distribuído.

**Não cita o que pode não existir.** Pode citar o que viaja no pacote (outra skill, um
`references/`, caminho que o setup cria) e o que é universal; não pode citar pasta de quem mantém,
arquivo de proposta, agente não instalado nem número de decisão. Os dois testes e o que fazer com a
citação que sai: `references/instrucao-nao-registro.md`.

## Alcance do `Agent()` — instalação por domínio

O ecossistema é instalável por partes: **nenhum agente pressupõe que outro domínio existe**.
Núcleo + um domínio é instalação válida, sem despacho central.

- **Chefe nasce com `Agent` sem lista no adaptador.** Lista nominal no `tools:` do chefe é proibida:
  a do agente fixado na pasta recorta o registro da sessão inteira (armadilha 13). No arquivo
  neutro, `despacha` do chefe lista o alcance padrão de `roteamento-agentes`.
- **Apoio nasce com lista curta da aresta do papel, ou sem `Agent`**, e devolve a quem chamou.
- Conduta de alcance é texto, na `protocolo-agentes`; trava técnica só por hook (armadilha 14).
- **Chefe pré-carrega `protocolo-agentes` e `roteamento-agentes`, sempre as duas.** Teto de 4
  skills pré-carregadas; exceção só por decisão nomeada do humano responsável (domínio de alto
  risco), e exceção nomeada não se "corrige" em auditoria.
- Chefe sem o domínio de que precisa **declara a lacuna e para**.

Por que a regra é essa: `references/composicao-dos-pacotes.md`.

## Convenção de skill, resumo portável

Família de nome, trava de alteração, um artefato só, teto duro de **7.168 B** no `SKILL.md` e
**1024 bytes UTF-8** na `description`, skill de terceiro que não se edita, segredo que nunca entra
na pasta: `references/convencao-de-skill-portavel.md`. Completo, quando disponível: `writing-skills`.

## Desacoplamento — mexer numa coisa deve mexer só nela

Editar um agente deve exigir editar **só aquele agente**; editar uma skill, **só aquela skill** — no
máximo mais esta ou a `protocolo-agentes`.

**Número que descreve população só fica onde é definição.** Fora dali é eco, e eco envelhece:
escreva "os demais agentes" e aponte a skill dona. **Mexeu em número de população, ou criou,
renomeou ou removeu agente: abra `references/desacoplamento.md` antes** — quem pode ter número,
como varrer, e as listas conferidas por suíte.

## Nome de agente: conferir antes de batizar

**Nunca escolha nome sem abrir a lista de nomes reservados do ecossistema**, a fonte de verdade:
nome com linha lá tem domínio, papel e, quando houver, um humano que responde pelo escopo. Nome que
exige explicação toda vez que é dito é nome ruim.

**Reserva não acontece na máquina de quem propõe.** Ao aprovar nome que não consta, devolva junto:

> ⚠️ **`<nome>` ainda não está reservado.** Peça a reserva ao humano responsável. Até a mudança
> entrar e o pacote ser atualizado, o nome segue disponível para qualquer outra proposta.

Nome reservado entra na lista e sai de qualquer catálogo de sugestões **na mesma passada**.

## Armadilhas técnicas já medidas

Defeitos mecânicos de `tools:`, `Agent()`, `description`, `skills:` e fim de linha:
`references/armadilhas-tecnicas-de-agente.md`. A numeração é identificador estável.

## Convenções para agente de desenvolvimento novo

Agente que entrega código, PR, documentação ou levanta requisito: **propor, nunca impor**, no corpo
dele, as convenções de `references/convencoes-agente-desenvolvimento.md`. Conferir antes de colar —
ele pode já ter regra equivalente ou incompatível.

## Publicar no marketplace

Grau do bump, bloco do changelog sem número e como abrir o PR com o template dentro do corpo:
`references/publicar-no-marketplace.md`.

## Escopo

Esta skill é de quem mantém a definição do ecossistema. Criação ou edição real de arquivo continua
exigindo proposta completa e aval humano explícito — a skill ensina a forma, não substitui o aval.
