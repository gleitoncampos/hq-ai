---
name: documentacao-produto
description: >-
  Use quando pedirem para escrever o release note de uma entrega, documentar a entrega para quem não
  é do time técnico, comunicar a novidade ao cliente por e-mail, infográfico ou mensagem curta,
  escrever o PRD de um produto (inclusive retroativo), registrar o que mudou numa versão, ou quando
  derem uma entrega pronta e pedirem o texto que a anuncia — inclusive para publicar na wiki do
  projeto. NÃO use para card do tracker de tarefas, para requisito e critério de aceite (`write-spec`),
  para documentação técnica de implementação (`documentation-and-adrs`), nem para disparar a
  comunicação: o envio é humano.
---
# Documentação de produto

## Os cinco moldes, e quando cada um

| Molde | Quando | Onde publica |
|---|---|---|
| **Release note interno** | Entrega concluída, público interno — comercial, CS, suporte. Pode citar stack, provedor e arquitetura | Documento de release notes da wiki |
| **Release note de cliente — infográfico** | Peça principal de uma novidade que o cliente precisa entender e usar. É a fonte das outras duas | Documento de release notes; a arte é produzida por quem faz design |
| **Release note de cliente — e-mail** | Aviso direto ao contato da conta, com o infográfico em anexo | Texto entregue a quem dispara |
| **Release note de cliente — mensagem curta** | Mesmo conteúdo do e-mail, formato de mensageiro, com emoji por benefício | Texto entregue a quem dispara |
| **PRD de produto-negócio** | Registro do que o produto faz e por quê — inclusive retroativo, consolidando o que já está em produção | Coleção de PRDs da wiki |

Estrutura seção a seção: `references/release-note-interno.md`, `references/release-note-cliente.md`,
`references/prd-produto-negocio.md`. **Nunca escreva de memória: abra o molde.** Como buscar, ler e
escrever na wiki: `references/publicar-na-wiki.md`.

## Antes de escrever — sempre

1. **Leia o documento irmão mais recente do mesmo tipo**, já publicado, e siga o padrão dele. Molde
   ensina a estrutura; o irmão mostra o tom em que o time está hoje.
2. **Confirme cada fato na fonte** — card, spec, PR, tela. O que você não conseguiu confirmar entra
   como `A CONFIRMAR`, nunca como afirmação.
3. **Título é campo separado**: o corpo nunca começa com `#`. Comece pelo texto ou por `##`.
4. **Documento novo tem dono de coleção.** Nunca crie documento solto — se a coleção não estiver
   clara, pergunte.

## Tom, por público

- **Cliente:** benefício primeiro, mecânica depois. Frase curta, segunda pessoa ("você define",
  "dá para começar por"). Sempre diga **o que era antes** e **o que muda agora** — a comparação é o
  que faz a novidade ser entendida. Nada de jargão interno, nome de serviço, provedor, repositório,
  fila, endpoint ou nome de time.
- **Interno:** mecânica primeiro, com o porquê da decisão. Pode citar provedor, arquitetura,
  fallback e limite. Traz **data de lançamento** e o que fazer quando o comportamento novo falhar.
- **PRD:** descritivo e neutro. Explica o problema antes da solução, e separa **regra de negócio**
  (o que o sistema decide) de **fluxo** (o que a pessoa faz). Exemplo real vale mais que adjetivo.

## Forma do documento — quem lê não tem a sessão para perguntar

Vale em todos os moldes. O porquê de cada uma: `references/forma-do-documento.md`.

- **Tabela antes de prosa.** O que cabe em tabela sai em tabela; diagrama que mostra a regra vale
  mais que o parágrafo que a descreve. Parágrafo que não muda uma decisão de quem lê, sai.
- **Texto curto, rigor intacto.** A régua da forma é a `caveman`: corta palavra, nunca dado. Na
  dúvida entre encurtar e perder precisão, mantém-se a precisão.
- **Referência a artefato de design sai como link navegável**, nunca como id interno, sempre que
  quem lê for pessoa. Artefato ainda não desenhado **não ganha link inventado** — é marcado como
  aguardando design.

## O que nunca entra

- **Nome de cliente, volume por conta, valor de contrato, dado pessoal, credencial ou print com
  dado real** — em nenhum dos cinco moldes, nem no interno.
- **Promessa de data futura** em texto de cliente. Roadmap não vai em release note.
- **Número inventado** — preço, percentual, prazo, capacidade. Sem fonte, não entra.
- **Comparação nominal com concorrente.**

## Fluxo de publicação

1. Identifique o molde pelo público e pelo tipo de entrega (tabela acima).
2. Abra o molde em `references/` e o documento irmão mais recente.
3. Redija na íntegra e **mostre o texto para revisão humana antes de publicar**.
4. Publique no endereço do molde, com o título no campo de título.
5. Devolva o **link** e o resumo do que entrou. Peça de cliente que depende de arte ou de disparo
   sai como **texto pronto**, e quem envia é a pessoa.

## O que esta skill não faz

- **Requisito, critério de aceite e card** — outro formato, outra skill.
- **Documentação técnica de implementação** — rota, payload, migration, guia de deploy.
- **Enviar e-mail ou mensagem**, publicar em rede social, ou produzir a arte do infográfico.
- **Decidir se a novidade deve ser comunicada** — isso é decisão de produto, não de redação.
