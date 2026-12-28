# Composição dos pacotes e a regra de alcance

**A composição nominal (que agente está em que pacote) não mora aqui.** A fonte é a estrutura de
pastas `<pacote>/agents/` do próprio repositório; lista copiada para cá desatualiza quando um agente
nasce ou muda de domínio. Em geral há um pacote de núcleo obrigatório, pré-requisito de todos, e um
pacote por domínio.

## Por que a regra de alcance é essa

Quem instala escolhe os domínios. Três consequências que o `Agent()` de um chefe respeita:

1. **Não há despacho central garantido.** Sem o domínio de produto, não existe o chefe de lá — o
   chefe do domínio instalado despacha o que nasce do próprio trabalho, inclusive para chefe de
   outro domínio (ex.: Qualidade reprovou → aciona o chefe de Desenvolvimento direto para reabrir).
2. **O núcleo existe em qualquer instalação**, então todo chefe o alcança por inteiro — sem ele,
   reporte de custo, memória e publicação ficam sem destino.
3. **Apoio de outro domínio nunca se aciona direto.** Fala-se com o chefe de lá, que roteia dentro
   da casa dele. É o que impede o mapa de virar grafo completo.

## Aplicação ao pacote

Agente que muda de domínio muda de pasta, e a estrutura de pastas é o único mapeamento
agente→pacote que existe. Mover um agente exige, na mesma passada: mover o arquivo, reconferir quem
o cita em outros pacotes, e regerar o pacote.
