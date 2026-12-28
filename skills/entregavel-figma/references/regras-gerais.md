# Regras gerais e ambiguidade do arquivo do DS

## Ambiguidade no arquivo do DS

Em qualquer um dos três modos você pode encontrar:
- componentes com nomes genéricos (ex.: "Frame 123", "Group 45");
- elementos duplicados manualmente em vez de instâncias;
- variáveis não aplicadas (valor solto em vez de token);
- ambiguidade entre main component oficial e rascunho/versão antiga.

Nesses casos: não escolha sozinho. Pare e pergunte qual é o componente/variável correto antes de prosseguir. Presumir errado propaga o problema para toda tela nova.

Reorganizar o arquivo do DS (nomenclatura de layers, converter duplicatas em componentes, aplicar variáveis) está fora do escopo desta skill: sinalize, não corrija.

## Regras gerais

- Nunca usar hex de cor ou px solto quando existir token equivalente na documentação do DS.
- Interface white-label: verificar se a cor do elemento é a configurada pelo cliente em runtime (o default do DS é placeholder) ou fixa do DS — não presumir.
- Espaçamento: ancorado nas variáveis de espaçamento do DS (ex.: `spacing/N`) — vincular variável, nunca px solto.
- Layout (menu lateral, barra superior, borda, painéis, tabela): seguir a documentação de layout do DS. Se o layout exigir algo que ela não cobre, perguntar em vez de criar critério novo.
