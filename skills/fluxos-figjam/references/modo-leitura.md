# Modo leitura/interpretação

1. Puxar o node relevante via `get_figjam` (fileKey + nodeId).
2. Identificar se é **Sitemap** (árvore, visão geral) ou **Fluxo** (sequência detalhada com
   condicionais e erros); ver `references/legenda.md`.
3. Traduzir forma + cor de cada nó pela legenda: tipo de elemento (tela, modal, ação, condicional,
   erro/aviso) e papel/dono (conforme a tabela de papéis do projeto).
4. Seguir os conectores e o texto neles para entender a lógica de decisão: "se sim"/"se não" ou a
   condição escrita no conector são especificação, não decoração.
5. Reportar estruturado: pontos de entrada, decisões principais, todos os desfechos de
   erro/exceção, e todo trecho agrupado em frame (sub-fluxo coeso).
