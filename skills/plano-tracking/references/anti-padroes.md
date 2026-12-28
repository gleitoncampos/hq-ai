# Anti-padrões de tracking

Sete erros que se repetem. Cinco deles só aparecem em produção, quando o dado já está
contaminado e não dá pra recuperar o histórico. Leia antes de instrumentar.

## 1. Disparo no render

**O erro:** colocar o disparo direto no corpo do componente, ou num efeito sem controle de
execução única.

**O mecanismo:** em desenvolvimento, o modo estrito do React monta, desmonta e remonta o
componente de propósito — o evento dispara **duas vezes**. Em produção dispara uma, então
o bug parece não existir. Pior: qualquer re-render por mudança de estado não relacionada
dispara de novo.

**O efeito:** contagem inflada, sem proporção fixa. Não dá pra corrigir dividindo por dois.

**Como evitar:** disparo amarrado ao **evento de negócio** (a resposta chegou, o usuário
clicou, a etapa concluiu), nunca ao ciclo de vida do componente. Quando tiver mesmo que ser
na montagem, com guarda explícita de execução única e teste que prova disparo único.

## 2. Evento em componente compartilhado disparando em contexto errado

**O erro:** instrumentar dentro de um componente reutilizado, assumindo que ele só aparece
naquele fluxo.

**O mecanismo:** o componente é usado em outros lugares. O evento dispara em todos eles,
com a mesma identidade, sem que ninguém tenha decidido isso.

**Por que é grave:** em front-end com muito componente reutilizado, a chance de o arquivo
que você quer instrumentar ser usado em outro contexto é a regra, não a exceção.

**Como evitar:** antes de escolher o arquivo de origem, verificar quem mais o importa. Se
for compartilhado, o disparo sobe para quem tem o contexto (a view, o container), ou desce
para uma propriedade que identifica o contexto — nunca fica implícito.

## 3. Payload inteiro

**O erro:** mandar o objeto de resposta, o formulário completo, ou o estado inteiro como
propriedade.

**O mecanismo:** ninguém escolheu o que ia junto. O objeto carrega campo que você não
olhou, e vai carregar campo novo quando o backend adicionar um, sem ninguém revisar.

**O efeito:** é a via mais comum de dado pessoal vazar para ferramenta de terceiro sem
decisão, sem base legal e sem ninguém saber que aconteceu.

**Como evitar:** propriedade é **lista explícita**, campo a campo, cada um com tipo e
classificação. Se a lista ficou longa, a pergunta de negócio está mal definida.

## 4. Front e back disparando o mesmo fato

**O erro:** os dois lados instrumentam "chamada iniciada", cada um por um motivo razoável.

**O mecanismo:** contagem dupla, mas não exatamente dupla — o front perde os casos de
usuário com bloqueador, o back perde os casos que morreram antes de chegar nele. Os dois
números ficam errados de formas diferentes.

**O efeito:** ninguém confia em nenhum dos dois, e a discussão vira "de qual número a gente
olha", que é a pior conversa possível sobre dado.

**Como evitar:** declarar a **fonte canônica** por fato, no plano, antes de instrumentar. O
outro lado, se precisar do dado, usa nome diferente e propósito declarado.

## 5. Dado pessoal em nome, propriedade ou querystring

**O erro:** usar documento, e-mail ou telefone como identificador; colocar nome de pessoa
no nome da propriedade; passar identificador pessoal na URL que a ferramenta de analytics
captura junto.

**O mecanismo:** a querystring costuma ser capturada automaticamente pela ferramenta, em
todo evento, sem ninguém pedir. O que estiver na URL está no painel.

**Como evitar:** identificador é sempre opaco. Nada de dado pessoal em nome de evento, nome
de propriedade ou URL. E conferir o que a ferramenta captura por padrão — não é o que você
mandou, é o que você mandou **mais** o que ela pega sozinha.

## 6. Evento sem pergunta

**O erro:** instrumentar "por garantia", "porque é barato", "porque depois alguém pode
querer".

**O mecanismo:** o evento entra, ninguém consulta, e ele passa a competir por atenção com
os que importam. Quando alguém finalmente for olhar, vai encontrar trinta eventos e não vai
saber quais são confiáveis.

**Como evitar:** a régua do plano — pergunta de negócio e dono, os dois, ou corta. Evento
pode ser adicionado depois; evento errado coletado por seis meses não pode ser desfeito.

## 7. Estado não terminal achatado em propriedade de status

**O erro:** tratar como desfecho final um estado depois do qual o processo ainda pode mudar
(timeout que ainda recebe resultado).

**O mecanismo:** um mesmo processo gera dois desfechos e a contagem se sobrepõe, ou o desfecho
tardio some.

**Como evitar:** máquina de estados antes do inventário; evento próprio para o estado não
terminal; marcador de reentrada no desfecho tardio. Método em `references/processo-assincrono.md`.
