# Catálogo de padrões e recomendações

Conhecimento sobre **como interpretar e agir**. Não é sobre defeito do produto (isso vai em `achados-de-produto.md`) nem sobre um cliente específico (isso fica fora da skill). Nunca incluir nome de cliente: cada padrão deve servir para qualquer análise futura.

Checar aqui antes de tratar algo como "achado novo": pode já ser um padrão conhecido. Padrão sustentado por poucos casos entra marcado como **hipótese em observação**, não como fato, e cai se aparecer contraexemplo.

## Padrões de leitura de dado

### Amplitude alta ≠ maturidade alta
Muitos webhooks configurados podem estar, na maioria, falhando. Sempre cruzar amplitude com saúde. Integração ampla e quebrada é pior sinal que integração enxuta e 100% saudável.

### Baixa amplitude pode ser arquitetura deliberada
Quando o produto é uma etapa de um processo de decisão do cliente, é comum configurar webhook só para o que "sensibiliza o sistema interno e dá continuidade a algo em andamento"; o resto é resolvido por relatório/dashboard. Antes de recomendar webhook novo por "baixa cobertura", testar essa hipótese.

### Baixa amplitude pode ser processo conduzido majoritariamente fora do produto
Às vezes o processo de negócio do cliente é bem maior que a integração, e o produto é uma peça pequena dele. Antes de ler baixa amplitude como imaturidade, considerar se há documentação própria do cliente (manual interno, fluxo de produto) que explique o processo maior. Isso muda a leitura.

### Hostname de ferramenta pública de teste = alta confiança de não-produção
Capturadores públicos de webhook, túneis de desenvolvimento local e serviços de mock são sinal forte. Domínio próprio com dev/hml/homolog/staging/test/sandbox/uat/qa no nome = indício médio. Domínio próprio sem esses termos = produção provável, não confirmada, se o sistema não tem flag oficial de ambiente.

### "Nunca disparou" tem duas leituras: nunca assumir uma sem checar
(a) Configurado, mas o fluxo de negócio nunca ocorreu: não é falha. (b) Configurado errado ou apontando para endpoint morto: o evento ocorre e nunca chega. Nenhuma tentativa de entrega → mais provável (a); tentativas com falha consistente → mais provável (b). Taxa baixa de disparo do mesmo evento na base inteira reforça (a), mas não prova.

### 404 vs. 400 vs. 500 indicam problemas diferentes
404 = endpoint não existe/não está no ar (ex.: ambiente de teste desativado). 400 = endpoint no ar rejeita o payload: bug resolvível do lado do cliente, não endereço abandonado. 500 = endpoint recebe e quebra ao processar: bug ativo de aplicação, o mais urgente dos três.

### Fan-out de um evento para vários domínios nem sempre é erro
Pode ser (1) resíduo de migração, em geral com um dos destinos morto/falhando; ou (2) arquitetura legítima, com sistemas internos diferentes precisando do mesmo evento, em geral com nomenclatura de sistema claramente distinta e todos saudáveis. Checar o padrão das URLs antes de classificar.

### Gap longo entre virar cliente e configurar a primeira integração
Antes de tratar como anomalia do cliente, verificar se o gap se repete em outras análises. Perguntar o motivo ao CS continua válido, mas não como se fosse incomum.

### Combinação de configuração ambígua
Combinação de flags cujo efeito real ninguém confirmou (ex.: modo de segurança desligado + opção de certificado ligada) aparecendo em vários clientes: sinalizar como pergunta técnica ao time de desenvolvimento, em vez de assumir um significado.

## Padrões de recomendação (evitar desperdício)

### Customização atrelada a processo interno de um único cliente
Recusar quando abrir precedente ou fugir da regra de negócio do produto, explicando que a alteração impactaria outros clientes, não que é limitação arbitrária. Diferente de melhoria genuína (que vai para `achados-de-produto.md`): aqui o pedido é bespoke por natureza.

### "Reenvio automático/infinito" de webhook em caso de falha
Não recomendar: resolve sintoma e cria risco de reprocessamento duplicado. Alternativa: webhook como gatilho, não fonte única de verdade, com reconciliação periódica via endpoint de consulta (buscar o recurso pelo ID salvo na criação).

### Contagem/funil agregado a partir de eventos isolados
Cada webhook chega isolado, sem noção do total; o cliente teria de persistir e correlacionar por ID do lado dele. Verificar primeiro se já existe relatório agregado via API que resolva sem desenvolvimento extra.

### Webhook novo sempre amarrado à pergunta que ele resolve
Nunca "cadastre esse também" genérico; "mais visibilidade" não basta para quem já opera no modelo "webhook só para ação imediata". Enquadrar no critério que o perfil do cliente já demonstrou usar.

## Perguntas de validação recorrentes (adaptar, não copiar)

- A ausência de webhooks operacionais é escolha ou desconhecimento?
- Os domínios duplicados/múltiplos são intencionais (sistemas diferentes) ou resíduo de migração?
- Como fazem o controle que nenhum webhook cobre hoje: outro mecanismo (relatório, processo manual) ou ponto cego real?
