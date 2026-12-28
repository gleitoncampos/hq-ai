# O diário da sessão — você anota, o legion consolida no fim

Vale para o chefe que abriu a sessão numa pasta de projeto mantida pelo legion. Você
escreve o diário enquanto trabalha e chama o legion **uma vez**, no encerramento. Sessão
que cai deixa o diário no disco.

**Quem não escreve diário:** quem foi despachado por outro agente, chefe inclusive — devolve no
retorno. Sessão aberta direto na pasta, por pessoa ou por processo, escreve. Chefe sem permissão de
escrita (ou cuja escrita é reservada a outro destino) manda a anotação ao legion com
`MODO: anotar` na primeira linha. Quem grava o próprio registro direto não tem diário.

## Ao abrir

1. Procure diário pendente: busca por `consolidated: false` com o caminho apontando para dentro de
   `_diário/` (busca de cima pode ser escondida por arquivo de ignore e voltar vazia sem aviso).
   Sem a pasta, não há pendência.
2. Achou um que não é desta sessão: pode ser de sessão em paralelo. Diga ao humano qual é e
   pergunte se aquela sessão acabou; só com o sim ele entra na consolidação desta. Sem humano ao
   alcance, não consolide diário alheio: deixe-o `consolidated: false` e nomeie-o no retorno.
3. Contexto compactado: releia o seu diário antes de continuar.

## O arquivo

`_diário/AAAA-MM-DD-<agente>-<NNN>.md`, ao lado da nota canônica do projeto. `<agente>` é o seu
nome, sem acento, minúsculo; `NNN`, o primeiro número livre do dia.

**Um diário aberto por vez, com o nome reservado na primeira anotação.** Crie-o com escrita que
falha se o arquivo existir. Recusado: o número é de outra sessão — tente o próximo, sem ler aquele
para gravar por cima. O último caminho que você criou é o único que esta sessão edita.

```
---
type: Anotação
projeto: <nome do projeto>
created: <AAAA-MM-DD>
reported_by: <agente>
consolidated: false
---

### <AAAA-MM-DD, e a hora se houver> · decisao | tarefa | estado | entrega | pendencia | retorno
<a anotação>

<!-- fim -->
```

Cada anotação nova entra **acima da âncora** `<!-- fim -->` (substituir a âncora pela anotação
seguida da âncora). Nada escrito se altera; correção é anotação nova que diz o que corrige.

## O que anotar, e quando

**Na hora**, antes do passo seguinte. Os campos que o diário precisa ter no fim são os de
`os-dois-reportes.md`, seção do legion; o que os preenche:

- decisão ou resposta do humano, mesmo a que não mudou o rumo: a frase literal, entre aspas, e a
  pergunta que ela respondeu;
- tarefa que mudou de estado: o ID, o estado novo e a prova;
- entrega ou medição, com o dado exato: caminho, hash, chave de tarefa, número com unidade;
- pendência, e de quem ela depende;
- arquivo criado ou descartado ao lado da nota: caminho, conteúdo e data;
- retorno de colega que muda o rumo: quem, o resultado, o que ficou sem conferir.

Não é narração: o que não toca a lista não entra; o que toca entra inteiro — o filtro é do
legion. Sessão sem nada a anotar não tem diário. Comprimido; dado exato não se abrevia.
Escreva o fato, sem dizer em que seção da nota ele cai.

**Nunca entra:** valor de segredo (só o nome da chave), dado pessoal (só o agregado), log bruto (só
o caminho e a linha decisiva). Nenhuma trava confere isso por você.

**Rodada autônoma usa este mesmo arquivo**, com uma anotação `retorno` por despacho; a frase do
humano fica literal. Rodada que atravessa sessões abre um diário por sessão. Não crie outro formato.

## Ao encerrar

1. Anote o que falta e chame o legion uma vez: `MODO: consolidar` na primeira linha, o
   projeto e o caminho de cada diário — não copie o conteúdo no prompt. Sessão sem humano não
   consolida: feche o diário (segue `consolidated: false`) e devolva o caminho; quem consolida é a
   sessão que fecha a rodada, uma vez, com a lista.
2. Enquanto ele consolida, não anote: o que entrar depois da leitura não chega à nota.
3. Falhou ou não está ao alcance: o diário fica `consolidated: false`. Diga ao humano.
4. A sessão continuou depois de consolidar: abra o próximo `NNN`.
