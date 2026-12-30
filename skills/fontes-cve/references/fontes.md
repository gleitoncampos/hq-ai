# Fontes, regras e limites

Medições de 2026-12-29.

## Qual fonte para quê

| Fonte | Para quê | Limite conhecido |
|---|---|---|
| Avisos do GitHub, por repositório | Graylog e OpenSearch: é o fabricante | Muitos avisos sem CVE. Sem chave, 60 pedidos por hora; o `opensearch` gasta 9 |
| Fortinet PSIRT (RSS e CSAF) | FortiOS | O RSS traz só os 50 avisos mais recentes. Há CSAF sem lista de produtos: a lista só existe na página |
| NVD, por CPE | Todo produto com CPE | Parcial desde 2026-04-15: CVE sem CPE não aparece. Sem chave, cerca de 5 pedidos em 30 s |
| NVD, busca por nome | CVE sem CPE que cita FortiOS, Graylog ou OpenSearch | Traz CVE de outro produto que só cita o nome: tudo sai `conferir` |
| Página do fabricante | MongoDB, PostgreSQL e sistemas | Leitura à mão |
| OSV | Pacote de distro e de linguagem | Nome errado devolve vazio, igual a pacote sem aviso |
| CISA KEV | Já explorado | Só com CVE |
| FIRST EPSS | Chance de exploração em 30 dias | Só com CVE |
| endoflife.date | Última versão do ramo e fim de suporte | O FortiOS vem sem a última versão |

KEV, EPSS e endoflife.date enriquecem: se falharem, o campo fica nulo e o veredito não muda.

## Armadilhas medidas

- **NVD por versão perde CVE.** A busca por `<cpe>:<versão>` devolveu 15 dos 71 CVEs do FortiOS 7.4.3,
  0 de 7 do OpenSearch 2.4.0 e 0 de 1 do Graylog 6.0.5. O script busca o produto inteiro e compara a
  versão ele mesmo. Vale para busca à mão: não confiar no filtro por versão.
- **FortiOS tem um buraco entre as fontes.** CVE-2026-84392, CVE-2026-84393 e CVE-2026-106174, de
  setembro e outubro de 2026, estavam sem CPE na NVD e fora do RSS. Por isso `fortios` nunca sai
  `NENHUM AVISO ENCONTRADO` sozinho: a página do PSIRT entra como fonte `manual`.
- **CVE sem CPE.** O CVE-2026-142307 ("Graylog through 7.2.3") não aparece na busca por CPE. A busca por
  nome o acha, com ruído: sem CPE vieram 8 CVEs para Graylog, 18 para FortiOS e 33 para OpenSearch, a
  maior parte destes de outros produtos. Para MongoDB (192) e PostgreSQL (302) o volume a torna inútil:
  ficam só com CPE e a página do fabricante.
- **Pacote binário na OSV.** `libssl3` no Ubuntu 24.04 devolve vazio; `openssl`, 63 avisos na primeira
  página. Vazio com a versão e sem ela sai como fonte `falhou`.
- **`v` na frente da versão na OSV.** Em distro, `v5.2.0` conta como maior que toda versão numérica: o `xz-utils`
  do Debian 12 devolvia 0 avisos, e 4 com `5.2.0` (medido em 2026-12-30). O script tira o `v`. Em `npm` e `Go` o
  resultado é o mesmo com e sem ele.
- **OpenSearch é vários repositórios.** O script lê o núcleo e os plugins que já publicaram aviso.
  Não cobre o OpenSearch Dashboards, que é outro produto. Aviso de plugin conta mesmo que a
  instalação não use o plugin: conferir antes de priorizar.
- **CVE em que o produto é só a plataforma** (`"vulnerable": false` na NVD) não conta.
- **Resposta vazia do produto inteiro** (NVD ou repositório de avisos) sai como fonte `falhou`: todos os
  produtos da lista têm aviso publicado.

## Como a versão se compara

- `afeta`, `nao_afeta` ou `conferir`; o que o script não entende é `conferir`.
- Vários limites superiores (`< 7.1.12, < 7.2.2`) são **um por ramo**, não "e": a 7.2.0 está afetada e
  a 7.1.12 não. Versão entre ramos sem limite próprio: `conferir`.
- `< 2.19.6, >= 3.0.0 < 3.7.0`: um limite superior isolado "ou" os pares. `2.0.x` é o ramo 2.0 inteiro.
- Limite com menos partes que a versão (`<= 7.4` diante da 7.4.3) pode ser a 7.4.0 ou o ramo: `conferir`.
- Limite `X.Y.0` em lista por ramo não cobre nada do próprio ramo: em `< 7.1.0, < 7.2.0`, a 7.1.5 é `conferir`,
  salvo se as corrigidas confirmam (regra abaixo).
- Limite isolado acima do início de um par (`>= 7.0.0, < 7.1.12, < 7.2.2`): fora do par e abaixo do limite
  isolado, `conferir`.
- Regra única: dentro da faixa, `afeta`. Fora da faixa, `nao_afeta` só se as corrigidas não desmentem;
  aviso sem lista de corrigidas vale pela faixa, salvo o fim inclusivo (regra abaixo). Com lista, ela confirma quando:
  1. há corrigida no vão, do fim do último trecho encerrado antes da versão até a própria versão
     (`<= 6.1.8`, corrigido em 6.0.10, versão 6.1.9: `conferir`; corrigido em 6.1.9: `nao_afeta`); e
  2. nenhuma corrigida maior que a versão pode valer para ela. Não vale a que fecha um trecho que começa
     depois da versão, nem a de outro ramo quando a corrigida do vão é do ramo da versão. Versão exata
     (`6.1.8, 7.0.3`) não diz onde o trecho começa e não conta aqui; ramo inteiro (`7.0.x`) conta.
  Versão anterior a tudo o que a faixa cita dispensa o item 1. Lista ilegível (`7.1.5 or later`) segue o
  item 2 na versão anterior a tudo; fora daí, só confirma a que é maior que todos os números da faixa e da lista com o maior número da lista
  depois do fim do último trecho encerrado. No resto, `conferir`. O CSAF da Fortinet segue a mesma regra, com
  a lista inteira de corrigidas.
- **Fim inclusivo sem corrigida** (`<= 7.2.2`, `7.2.0 - 7.2.2`, `7.2.2`, ou `versionEndIncluding` na NVD): a faixa
  não diz que a 7.2.3 corrige. Versão maior que o fim e do mesmo ramo é `conferir`; de outro ramo, `nao_afeta`. O
  ramo é `X.Y`; no PostgreSQL a partir da 10, só `X`.
  Versão exata na NVD (CPE `7.2.2`) segue a mesma regra em `graylog` e `opensearch`, que concluem sem fonte
  `manual`: os CVE-2026-1435 a 1441 têm só a CPE 2.2.3, e nada diz que a 2.2.4 corrige. Em `fortios`, `mongodb` e
  `postgresql` não entra: somaria até 29 `conferir` por consulta (medido em 2026-12-30), e a página do fabricante
  já é leitura obrigatória.
- Par vazio (`>= 7.1.0, < 7.1.0`) e limite zero (`< 0`) são marcador, não faixa: `conferir`.
- Só limite inferior (`>= 6.3.0`): decidem as versões corrigidas do aviso; sem elas, `afeta`.
- Versão com sufixo não numérico (`7.1.0-rc1`): sempre `conferir`.
- Fortinet: ramo que o aviso não cita é `conferir`, salvo se for mais novo que todos os citados. Versão em
  investigação também é `conferir`.
- O mesmo CVE em duas fontes é uma linha só. Se uma diz `afeta` e a outra `nao_afeta`: `conferir`, com
  as duas faixas. CVE sem CPE não conta como opinião: se o fabricante avaliou o mesmo CVE, vale a dele.
  O mesmo vale para o `conferir` que vem só do fim inclusivo ou da versão exata da NVD.
- `nao_afeta` que só a NVD tem não aparece na saída: é o histórico do produto.
- OSV: a fonte já filtra pela versão; tudo o que ela devolve é `afeta`. Curinga (`4.17.x`, `latest`) ou
  intervalo no lugar da versão sai como fonte `falhou`.

## Incluir produto em `produtos.json`

Confirmar cada campo em resposta real antes de gravar: `cpe` (sem a versão), `palavra` (nome para a busca
de CVE sem CPE; medir o volume antes), `partes` (quantos números tem a versão completa), `ghsa` (`repo` e
`pacote`, regex que casa com os nomes de pacote dos avisos), `fabricante`, `url_fabricante` e `endoflife`.
O regex exclui só o nome inteiro de outro produto: nome novo ou combinado conta, em vez de sumir. Produto sem fonte
própria do fabricante no script leva `fabricante` `manual`.
