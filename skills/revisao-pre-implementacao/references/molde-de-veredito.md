# Molde de veredito, e por que o gate não guarda mapa

## Por que não há mapa de agente → skill

Um mapa "quem produz → qual skill rege" parece o coração do gate e é a parte que mais envelhece:

- **Envelhece por fora.** Conceder uma skill nova a quem produz passaria a exigir editar também
  este arquivo — uma edição que não é sobre o gate, feita num arquivo que não é o dono do assunto.
- **Chega quebrado em instalação parcial.** Quem instala só um domínio recebe um mapa citando papel
  que não existe na máquina dele.
- **Duplica dono.** A ligação entre quem produz e a skill que o rege já mora no arquivo de quem
  produz. Dois donos divergem, e ninguém percebe até alguém agir pela versão errada.

A declaração de origem resolve os três de uma vez: o dado chega junto com a entrega, sempre atual,
e este arquivo não precisa saber quem existe.

## Veredito aprovado — exemplo

> **Aprovado** · rodada 1
> **Cobertura:** conferidos os 9 itens do checklist da seção declarada; o artefato foi lido
> integralmente pelo link entregue.
> Nenhum desvio.

## Veredito reprovado — exemplo

> **Reprovado** · rodada 1
> **Cobertura:** conferidos 9 de 9 itens; 2 desvios.
>
> 1. **O que está:** critério de aceite escrito em prosa corrida.
>    **O que deveria ser:** uma condição por linha, no formato condição → resultado.
>    **Fonte:** skill declarada, seção "Formato do critério de aceite".
> 2. **O que está:** estado de erro ausente.
>    **O que deveria ser:** os quatro estados obrigatórios, cada um nomeado.
>    **Fonte:** skill declarada, seção "Estados obrigatórios".

## Veredito aprovado com observações — exemplo

Só existe quando a skill de origem classifica os itens dela em **dura** e **recomendada**.

> **Aprovado com observações** · rodada 1
> **Cobertura:** conferidos os 9 itens do checklist da seção declarada; 1 desvio, de item
> marcado `[recomendada]` pela skill de origem. Nenhum desvio de item `[dura]`.
>
> 1. **O que está:** espaçamento entre dois elementos abaixo do piso da skill de origem.
>    **O que deveria ser:** o piso que ela declara.
>    **Fonte:** skill declarada, seção "Espaçamento", item `[recomendada]`.

## Veredito por origem — os dois casos

> **Reprovado — origem não declarada** · a entrega não diz sob qual skill foi produzida, e o pedido
> feito na rodada anterior não foi respondido. Sem régua declarada não há conferência possível.

> **Reprovado — origem incompatível** · entregue um board de telas; a skill declarada cobre redação
> de documentação. Uma das duas coisas está errada: a declaração ou a entrega.

## A regra que sustenta os exemplos

Desvio sem os três dados — o que está, o que deveria ser, a seção exata — não é desvio, é opinião.
Opinião de conformidade sem fonte é o que o gate existe para não produzir: quem recebe o veredito
precisa poder conferir a fonte sem perguntar nada a quem o escreveu.
