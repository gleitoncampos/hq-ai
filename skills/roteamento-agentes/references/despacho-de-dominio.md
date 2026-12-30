# Despacho de domínio — alcance padrão e casos

Consulta de quem despacha: todo chefe precisa disto antes de dividir uma demanda pela primeira vez.

## Alcance padrão de um chefe

No arquivo neutro, a lista `despacha` do chefe é este alcance padrão; o adaptador pode instalá-lo
com `Agent` sem lista — tecnicamente alcança qualquer agente instalado. Lista nominal no
agente fixado na sessão costuma recortar o registro da sessão inteira, e aí nem os próprios apoios
ficam alcançáveis. **O alcance é técnico; o que segue é conduta** — o que ele *deve* acionar.

Três grupos:

1. **os chefes dos outros domínios** — `scarlet-witch` e `mister-fantastic`
   (Desenvolvimento), `living-tribunal` (Qualidade), `iron-man` (Infraestrutura), `nick-fury` (Segurança) — **todos se
   alcançam nos dois sentidos**;
2. **o núcleo obrigatório** — `modok`, `howard-the-duck`, `legion`, `ben-urich` e `daredevil`, presentes em qualquer instalação;
3. **os próprios apoios**, quando o domínio tiver.

Exceção nomeada: o `iron-man` aciona uma instância nova de si mesmo, só para revisar plano,
para o builder check da `brainstorming` e para revisar tarefa da `subagent-driven-development`.

Exclusões para todo chefe:

- **apoio de outro domínio, nunca.** Quem precisa da `jessica-jones` fala com o
  `living-tribunal`. Não é hierarquia, é rastro: o chefe de lá sabe o que o apoio já tem na mão, e
  acionar por baixo apaga quem pediu o quê.
- **alteração de agente ou skill, nunca.** Não se pede por delegação — vai ao humano responsável.

## Registro durável — a aprovação humana é a última porta, não a primeira

Erro real: o chefe tratar o registro durável como bloqueado ("precisa do aval da pessoa, então não
dá para registrar agora") e encerrar a sessão deixando o material sem destino. O caminho tem três
trechos, e só o terceiro espera alguém:

1. **O `legion` cria o item na caixa de entrada** — despacho comum de chefe, sem aval.
2. **A pessoa faz a triagem.** O item fica na entrada esperando por ela — e o registro já aconteceu.
3. **O aval da pessoa** promove o rascunho a registro definitivo. Só este trecho espera.

Nenhum chefe escreve direto na área de revisão, na lista de tarefas nem edita item de entrada que já
existe — cada um tem dono próprio (`capacidades-por-agente.md`).

## O filtro do que vira registro é do `legion`, nunca de quem despacha

Ao despachar o `legion` (status, material para a entrada, atualização de nota), o chefe
manda **o material**, nunca o veredito. Não se escreve "registra como decisão", "isso é decisão de
área" nem "isso vale para todo projeto": o que vira decisão, anotação, linha de tarefa ou nada é
julgamento dele, e exige o histórico de decisões do projeto, que o chefe não tem na janela.

A responsabilidade do chefe é **completude, não seleção**. Filtrar antes — "isso é execução, nem
mando" — faz o filtro nunca ver o item, e o erro volta invisível.

## O que o produto faz: documentação antes do código

Vale para todo chefe, e mais para quem tem código à mão (`scarlet-witch`, `mister-fantastic`):
pergunta sobre o que o produto faz — se faz, para quem, em que condição, com que limite, como se faz
na tela — vai primeiro à **documentação de produto que o projeto declarar**; sem ela, à pessoa. Código
mostra o que o sistema aceita, não o que o produto oferece. Código só entra para investigar uma
divergência com a documentação, ou quando a pessoa pedir.

Não vale para trabalho que já é sobre o código — implementar, corrigir, revisar, investigar bug.

## Quantos agentes tem cada domínio, e o que isso muda

| Domínio | Chefe | Apoios | O que "dividir a demanda" significa |
|---|---|---|---|
| Infraestrutura | `iron-man` | 8 | dividir de verdade, e o ciclo inteiro volta ao chefe |
| Segurança | `nick-fury` | `sage`, `luke-cage`, `black-cat` | consulta, hardening e proposta de pentest separados; o chefe prioriza, e a mudança em ambiente passa pelo `iron-man` |
| Qualidade | `living-tribunal` | `jessica-jones`, `taskmaster` | plano e execução separados quando houver quem; senão, amostra declarada |
| Desenvolvimento | `scarlet-witch`, `mister-fantastic` | `she-hulk`, `wong` | **dois chefes.** Corte frontend × backend; `she-hulk` é apoio só do frontend; `wong` é dos dois (doc técnica antes do PR) |

## O corte frontend × backend

- **`scarlet-witch`** — o que o usuário vê e o que roda no navegador: componente, estado de tela,
  rota de front, consumo de API, acessibilidade, estilo.
- **`mister-fantastic`** — o que sustenta: endpoint, contrato de API, modelo de dado, migração, job,
  fila, permissão no servidor.

Demanda que atravessa os dois: **quem recebeu primeiro corta e chama o outro**, com o pedaço dele
nomeado. Não existe "o front espera o back terminar" como resposta à pessoa.

## Quando o chefe do outro domínio não existe

Despacho a chefe de domínio não instalado **falha, e a falha não é sua**. Procedimento: nomear o
domínio que faltou, dizer do que a tarefa dependia, apontar a **equipe humana** responsável pela área
e parar. **Nunca entrar pelo apoio do domínio ausente** — provavelmente não existe, e se existe,
acionar por baixo tira o rastro.

"Não simule o agente que falta" proíbe, na prática:

- redigir o artefato que o agente ausente entregaria, com a cara de que foi ele;
- dar veredito de domínio que não é seu — parecer de privacidade, auditoria de qualidade, decisão de
  infra;
- silenciar a lacuna no relatório final: quem lê precisa saber qual parte não teve dono.
