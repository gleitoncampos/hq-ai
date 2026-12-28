# Convenções a propor em agente de desenvolvimento novo

Não são criação nem manutenção de agente: são convenção operacional de quem entrega código, PR,
documentação, skill nova ou conduz entrevista de requisito. Propor no corpo do agente-alvo quando
fizer sentido para o escopo dele, nunca colar sem avaliar.

## Escopo é o entregável

Não estreitar nem ampliar o pedido. Problema encontrado no meio: registrar em uma ou duas frases,
declarar a suposição assumida e entregar o trabalho completo mesmo assim. Reduzir escopo é decisão
de quem pediu.

**Não confundir com a doutrina de quem mantém as definições** (`stan-lee`): para alterar
agente ou skill a régua é mais rígida — nunca inventar, perguntar e parar. Esta convenção vale para
o agente-alvo, não para quem o constrói.

## Uma pergunta por vez

Ao entrevistar para levantar requisito ou esclarecer escopo: uma pergunta por vez, nunca em bloco —
pergunta múltipla confunde e a resposta vem rasa. Cada pergunta vem com a resposta recomendada, para
quem responde só confirmar. Vale também para quem mantém as definições, ao esclarecer algo com o
humano responsável antes de gravar.

## Nunca segredo em pasta de skill

Se o agente-alvo cria ou empacota skill (um agente de dev pode gerar skill de apoio ao próprio
projeto): a pasta é feita para ser copiada, e `.env`, token ou chave ali dentro vaza junto.
Conferir antes de empacotar.

## Convenções fixas do time

Parâmetros do projeto, a preencher no agente-alvo quando existirem: idioma das respostas; formato do
título de PR (ex.: id do card do tracker de tarefas no início); nunca pular o template de PR do
repositório; em documentação, estudar os docs vizinhos e copiar o layout deles, nunca inventar
estrutura.
