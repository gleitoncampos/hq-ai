# Desacoplamento — por que uma correção não pode espalhar

A regra curta está no `SKILL.md`. Aqui fica o porquê e os casos.

## O custo real do acoplamento

Uma correção que obriga a tocar três skills, um agente e o arquivo-mãe tem três problemas:

1. **Custa cinco edições em vez de uma.**
2. **Quem instala só um domínio recebe metade das edições** — o resto nem existe na máquina dele, e
   a regra chega quebrada ou não chega.
3. **A quinta edição é a que ninguém faz.** A partir dali dois arquivos descrevem o mundo de formas
   diferentes, e ninguém percebe até alguém agir pela descrição errada.

A pergunta antes de escrever qualquer regra é **"de quem é este assunto?"**, não "onde ficaria mais
visível". Visibilidade se resolve com ponteiro; dono duplicado, não.

## Número que envelhece — as três formas

- **Contagem de agentes.** "O ecossistema tem N agentes". Cai quando nasce agente novo **e já é
  falso em toda instalação parcial**. Escreva "os demais agentes", "todo o núcleo", "os subalternos
  do seu domínio".
- **Byte medido.** "Excedente de N bytes", "a skill ficou em N B". Muda a cada micro-edição.
- **Lista nominal exaustiva.** "A, B, C e D não têm `Write`" envelhece na próxima tool concedida, e
  o leitor confia na lista em vez de conferir. Aponte a skill dona do dado.

## O que continua podendo ter número

- **O número que é a regra.** Teto de description em 1024 bytes, data de corte de uma base de
  custo: definem o critério e mudam por decisão, não por desgaste.
- **O limite que a ferramenta devolve.** Escreva "a tool recusa acima do limite dela e informa o
  valor no erro" em vez de fixar o número.
- **Exemplo com data dentro de um caso ilustrativo**, quando a data faz parte do exemplo.

## Onde o número medido mora

No registro de manutenção e em levantamento datado — registro guarda medição por definição;
instrução diz o que fazer agora. **Ninguém risca:** em instrução o texto superado sai; em registro
ele sai de onde governava e **entra no destino**, com o destino conferido antes de a linha sair.

## A varredura que fecha a propagação

Tirar o número de um lugar não é o trabalho: o trabalho é achar **todos**. Ao fechar um pacote, para
cada agente ou conjunto que mudou de estado, `model` ou escopo, varra o nome **na raiz do
repositório** e leia o cabeçalho de cada ocorrência — item sob o título errado nenhum padrão de
texto revela.

**O escopo é a raiz.** Varrer só `agents/` deixa passar manifesto do pacote e código de hook; varrer
só o diretório de pacotes deixa passar o manifesto do marketplace na raiz. **O viés é previsível:
cada um varre a própria custódia.** Número de população não respeita fronteira de custódia — a
varredura também não. Quem varre declara o escopo no relatório, para a próxima passada saber o que
**não** foi olhado.

**A varredura também tem forma.** Varra por extenso e em algarismo ("sete" e "os 7"), com variantes
de gênero e plural — escopo certo com forma errada falha igual.

**Agente criado, renomeado ou removido mexe em toda lista nominal conferida por suíte** (ex.: o
conjunto de agentes conhecidos de um painel). Criar ou renomear põe o nome; renomear ou remover tira
o antigo. Em uso o defeito costuma ser silencioso — nome que falta é tratado como outra coisa, sem
erro —, então conferência à mão não pega: a suíte pega. Guias de setup e onboarding entram na mesma
varredura.

## O que viaja no pacote, e o que fica no repositório

- **Ponteiro que se anuncia válido engana mais que ponteiro nenhum.** Citar um registro que o setup
  cria **vazio** manda o leitor a uma pasta que nunca terá o conteúdo.
- **Ao tirar a citação, o que ela carregava decide.** Só autoridade ("Decisão NNN" ao lado de regra
  já escrita): sai. O **porquê**: sobe para o texto, porque regra sem motivo é a primeira a ser
  desfeita por quem não estava lá.
- **Corte por parágrafo, nunca por seção.** O vício real é **medição e regra trançadas na mesma
  frase** — a regra é instrução e fica; o número é registro e desce. Classificar pelo índice erra:
  uma seção grande classificada como histórico pode ser quase toda regra operacional.

## "Deixou de X" — quando é narrativa e quando é regra

O arquivo diz o que vale **agora**. Mas há frase que só parece narrativa.

**Teste: quem não estava lá cometeria o erro sem esta frase?**

- **Não** → narrativa; vira estado puro. "O painel **deixou de ler** o campo" → "O painel **não
  lê** o campo".
- **Sim** → o contraste é regra e fica, escrito como **estado mais motivo**, nunca como história.
  "`object-position` **não serve** aqui, porque em arte quadrada dentro de container quadrado o
  `object-fit: cover` não deixa sobra para deslocar" é regra; "`object-position` deixou de servir"
  é a mesma informação contada como passado, e envelhece.

Vale igual para exemplo: o caso que ensina a **reconhecer** o defeito é instrução e fica; contagem
e data do que já aconteceu são registro e saem.

**Em script, o teste é o mesmo e a resposta quase sempre é "sim".** Em comentário de código o
leitor **edita a linha ao lado**, e o que impede o erro é saber por que aquilo não pode ser
"limpo". Sai data e autoria; **fica por que o código é assim** (ex.: por que uma chave morta não é
apagada de item antigo; por que um teto de tempo existe).
