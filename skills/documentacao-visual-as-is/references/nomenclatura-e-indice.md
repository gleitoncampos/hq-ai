# Nomenclatura de arquivo e formato do índice

## Nome do arquivo

Estrutura: `<prefixo-fixo>_<código-do-estado>[__detalhe-em-kebab-case].<extensão>`

- **Prefixo fixo**: marca curta que identifica "isto é captura AS-IS" (ex.: `asis_`) — distingue
  de qualquer outro asset na mesma pasta/ferramenta.
- **Código do estado**:
  - Se já existe taxonomia formal de artefato/tela (spec, sistema de nomenclatura aprovado), usar
    exatamente esse código — não inventar outro.
  - Se não existe, usar código **provisório** derivado do nome real do estado no código-fonte
    (enum/variável/rota) e sinalizar no índice que é provisório, sujeito a renomeação. Não criar
    taxonomia formal por conta própria — essa decisão é de quem desenha o fluxo/arquitetura de
    informação, não de quem captura.
- **Sufixo de detalhe** (opcional): quando mais de uma imagem representa variações do mesmo
  código sem código formal próprio (ex.: a mesma tela em três plataformas, o mesmo erro com
  mensagens diferentes) — descrever a diferença em poucas palavras, kebab-case, sem acento/espaço.

Nunca usar o sufixo para corrigir ou opinar (ex.: não nomear `__deveria-ter-icone`). Nomear pelo
que a tela mostra, não pelo que faltou — isso vai na descrição do índice.

## Arquivo-índice ao lado das imagens

Um arquivo de texto (ex.: `INDEX.md`) por lote de capturas, contendo:

1. **Aviso de proveniência do código**: códigos oficiais (citando a fonte) ou provisórios
   (avisando que serão renomeados).
2. **Tabela** arquivo → código/estado → descrição curta → observação. A observação recebe gaps já
   conhecidos antes da captura, achados novos e o motivo específico de estado não capturado.
3. **Parágrafo de método reproduzível**: comando exato para rodar o sistema, como cada estado foi
   disparado (rota, valor de mock, parâmetro) e qualquer comportamento de ambiente não óbvio (ex.:
   "o fluxo grava estado em cookie/sessão — cada variação precisa de contexto de navegador limpo,
   senão reconecta no estado anterior").

Sem o parágrafo de método, a captura vira foto estática sem utilidade para quem estender o
trabalho depois.
