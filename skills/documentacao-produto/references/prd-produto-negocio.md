# PRD de produto-negócio — molde

Registro do que o produto faz e por quê, para quem precisa entender a decisão sem ler código.
Vale também **retroativo**: consolidar o que já está em produção é uso previsto, e a linha de
metadados diz isso em voz alta. Vive na coleção de PRDs da wiki.

## Cabeçalho

```
<MARCA> · <PRODUTO>
PRD — <Nome da funcionalidade> (<qualificador, quando ajudar>)
<natureza do documento> · <versão> · <data> · Autoria: <quem escreveu>
```

A **natureza** é explícita: "Documento retroativo · consolidação do que já está em produção" não é
o mesmo que um PRD que antecede a construção, e quem lê precisa saber qual dos dois tem na mão.

## Seções, nesta ordem

1. **Contexto e problema** — o mundo antes da funcionalidade. Explique o mecanismo que falhava e,
   quando houver, **dê os exemplos concretos numerados** ("Exemplo 1 — <caso>"). É a seção que mais
   envelhece bem: ela é a razão de tudo o que vem depois.
   ⚠️ Diga também **o que o problema não é** — evita que a leitura futura conclua algo mais amplo
   do que aconteceu.
2. **Objetivo e valor** — objetivo principal em uma frase **verificável** (com o número, quando
   houver critério numérico), objetivo secundário, e o valor para o negócio em termos de risco
   evitado ou ganho medido.
3. **Usuários e papéis** — tabela `Papel | Descrição | Acesso`. Um papel por linha, incluindo os
   papéis internos.
4. **Visão geral do fluxo** — o caminho do começo ao fim, em passos, do ponto de vista de quem
   opera.
5. **Regras de negócio** — o coração do documento, quebrado em subseções por etapa do ciclo
   (elegibilidade e roteamento · fila e distribuição · execução · conclusão e auditoria ·
   configuração administrativa · visibilidade operacional). Cada regra é uma afirmação sobre o que
   o sistema decide — não sobre o que a pessoa faz, que é fluxo.
6. **Fora de escopo** — lista do que ficou deliberadamente de fora. Sem esta seção, toda ausência
   vira dúvida ou promessa.
7. **Próximos passos** — o que está em aberto, com data quando houver, separando o acordado do
   **"nice to have"**.
8. **Anexo operacional**, quando existir operação humana: a rotina do turno, o que o operador
   responde, a regra de pontuação, o critério de resposta por pergunta, e as referências de
   produtividade (alvo e excelência). É o material que treina quem vai executar.

## Regras de escrita

- **Regra de negócio e fluxo não se misturam.** Se a frase começa com "o operador clica", é fluxo.
  Se começa com "itens com score entre X e Y são retidos", é regra.
- **Critério numérico é escrito como número**, e sem número o objetivo não é verificável.
- **Nada de dado de cliente nominal, volume por conta ou valor de contrato** — nem em exemplo.
- **Autoria é o nome de quem escreveu**, e versão sobe a cada revisão publicada.
- Tabela para papéis, faixas e comparações; texto corrido para o contexto.
