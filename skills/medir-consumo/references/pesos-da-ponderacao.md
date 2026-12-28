# Pesos da ponderação por atividade

## Os quatro pesos

| Campo do `usage` | Peso |
|---|---|
| `input_tokens` | 1 |
| `output_tokens` | 5 |
| `cache_read_input_tokens` | 0,1 |
| `cache_creation_input_tokens` | 2 |

Ponderado = `input×1 + output×5 + cache_read×0,1 + cache_creation×2`, aplicado **por turno já
deduplicado** e somado depois — nunca sobre o total agregado, que perde a quebra por atividade.

## De onde eles vêm

São os mesmos pesos que o próprio Claude Code usa — lidos nas constantes do binário da versão
**2.1.296**, não inferidos. A versão fica escrita porque o valor pode mudar numa versão futura:
divergiu, remede antes de ajustar. Eles aproximam custo relativo, não preço.

## Por que ponderado pode parecer "errado" e não estar

Ponderado **maior** que bruto é sintoma de erro de escopo — normalmente bruto somado só do
principal contra ponderado somado de tudo. A exceção legítima é a sessão minúscula em que quase
todo o volume é `cache_creation` (peso 2): aí o ponderado passa o bruto de verdade, e isso se
**anota como nota**, não se corrige.

## O que fazer com divergência

Outro cálculo chegando a um total diferente **não autoriza ajustar peso nenhum**. A divergência
vira ressalva no pacote, com os dois números e a origem de cada um. Peso que se mexe para o total
fechar deixa de medir qualquer coisa.

## Por que o total ainda pode diferir do da ferramenta

Mesmos pesos não garantem mesmo total, e a diferença **não é erro a corrigir aqui**. A ferramenta
não soma peso × token direto: distribui o consumo entre grupos (instruções, conversa, cada
ferramenta, subagentes), limita a parcela de leitura de cache pelo tamanho estimado dos blocos e
arredonda cada grupo. Bloco cujo tamanho ela não consegue estimar **conta como zero**, e ela avisa.

Esta contagem soma o turno inteiro, sem repartir por grupo: é mais simples de conferir e não perde
bloco não estimado. Comparando os dois, a diferença se reporta como **ressalva** — nunca ajustando
peso para fechar.
