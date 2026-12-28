# Exemplo anotado: fluxo de entrada do usuário final

Exemplo ilustrativo de nível de detalhe e estrutura esperados: uma plataforma em que o usuário
final entra numa sessão por link. Os nomes são fictícios; o que importa é o padrão. Em board
antigo que use `DIAMOND` para Modal, ler como `SPEECH_BUBBLE` (legenda, "Vocabulário de mercado").

## Estrutura

Uma única seção combina o sitemap amplo da jornada ("SITEMAP: PLATAFORMA DO USUÁRIO FINAL") com o
detalhamento passo a passo de sub-jornadas: visão geral à esquerda, detalhamento condicional
crescente à direita. Não são dois boards, é uma continuidade.

## Padrões de construção

1. **Início nomeado na cor de papel de quem inicia.** Duas `ELLIPSE` de início ("Link para agendar"
   e "Entrar na sessão"): dois pontos de entrada, cada um abrindo seu ramo.
2. **Condicional de configuração antes de decisão de sistema.** "Formulário habilitado?"
   (`PARALLELOGRAM_RIGHT`) decide se passa pela tela de formulário: configuração que o cliente da
   plataforma liga/desliga, não checagem técnica.
3. **Cascata de erros a partir de uma decisão.** Um `SHIELD` ("O link está correto e válido?") abre
   em vários `OCTAGON` de erro numerado simultâneos, todos partindo do mesmo nó: decisão com
   múltiplos desfechos de falha, não cadeia sequencial.
4. **Causa raiz do erro em `SHIELD` anexo.** Quando o porquê do erro não é óbvio pelo nome, um
   `SHIELD` conectado ao `OCTAGON` explica em texto mais longo (ex.: "Permitia na criação do link,
   mas não permite mais no momento do acesso").
5. **Sub-fluxo isolado em `frame`.** "Tela: Sessão em andamento" (chat, controles, avaliação final)
   fica num `frame` próprio dentro da seção maior: unidade coesa com várias ações internas.
6. **`PREDEFINED_PROCESS` para o que a tela exibe.** "Exibe: nome do operador", "Exibe: vídeo do
   usuário" não são telas novas, são informação dentro da tela atual.
7. **Fila com variações de estado.** Usuário presente × ausente, tempo de reconexão configurável e
   um estado especial (prioridade não visível ao usuário) explicado por texto no conector com a
   regra de negócio, não só o rótulo da condição.

## O que replicar

- Início/fim nomeados explicitamente, com a cor de papel de quem inicia a jornada.
- Toda tela nomeada "Tela: [nome curto]", nunca só "Tela".
- Condicional de configuração em `PARALLELOGRAM_RIGHT`; condicional técnica em `SHIELD`.
- Erros sempre numerados; número já existente em outro fluxo é reaproveitado.
- `frame` em todo trecho que é uma tela com múltiplos sub-estados/ações.
- Texto no conector sempre que a transição tiver regra de negócio não óbvia.
