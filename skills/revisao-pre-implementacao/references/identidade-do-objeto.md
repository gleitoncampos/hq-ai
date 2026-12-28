# Identidade do objeto conferido — por que o nome lido não basta

## Três leituras do mesmo objeto

Uma variável de biblioteca de design tem ao menos três leituras: o caminho na coleção
(`brand/accent-default`), o nome de código — o code syntax, que a leitura voltada a
desenvolvimento devolve — e o valor resolvido no modo do frame (`#3366CC`). Quem vincula lê o
caminho; quem confere com ferramenta de leitura de código lê o nome de código. Os dois discordam
sobre um objeto que pode ser o mesmo, e a rodada se gasta sem que nenhum esteja errado.

## Por que valor igual não é prova

Tokens distintos resolvem o mesmo valor por desenho — num design system típico, `brand/accent-default`
e `primary-default` resolvem a mesma cor no modo claro. "Mesma cor" aprovaria token trocado.

## Por que nome de código divergente é achado, não desvio

O nome de código é o que chega ao código. Divergindo do nome documentado, o defeito mora na
biblioteca de origem, que quem produziu não edita. Reprovar pune quem não pode corrigir; calar
deixa a divergência chegar à implementação, onde o nome de código pode ser outro token, com outro
valor em outro produto. O achado leva o caso a quem decide, sem travar a entrega.
