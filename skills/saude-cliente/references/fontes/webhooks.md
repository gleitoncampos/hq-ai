# Fonte: webhooks

Como extrair sinal de uma planilha/CSV de configuração e entrega de webhooks. Cobre só a extração; o raciocínio dos eixos está no `SKILL.md`.

## O que este dado mostra (e o que não mostra)
Webhooks mostram só o lado **produto → cliente**: o que o cliente está pronto para receber. Não mostram uso ativo de API pelo cliente (outra fonte). Deixar isso explícito em qualquer leitura feita só com webhooks.

## Passo 0 — Fixar a régua de eventos
Usar como régua a lista de códigos técnicos de evento que aparecem nos dados reais, não a lista da documentação pública: as duas costumam divergir. Divergência é achado de produto (`../achados-de-produto.md`). Antes de assumir que um payload permite correlação (por chamada, cliente, usuário) ou que uma opção de "dados completos" muda o payload, conferir na documentação de cada evento.

## Passo 1 — Separar conta real de conta interna/teste
Filtrar contas com padrão de nome interno (nome da própria empresa, TESTE, SANDBOX, HML). Cuidado com prefixos curtos ambíguos: podem ser abreviação de cliente real. Na dúvida, confirmar pelo domínio do webhook antes de excluir. Nunca misturar com cliente real em agregação.

## Passo 2 — Amplitude e saúde por cliente
- **Amplitude:** quantos dos eventos possíveis estão configurados.
- **Saúde:** cada webhook como saudável (entrega recente com sucesso) / falhando (tentativa com erro) / nunca disparou (sem tentativa registrada).

**Nunca concluir maturidade só pela amplitude.**

## Passo 3 — Classificar ambiente de destino
1. **Ferramenta pública de teste** (alta confiança): captura pública de webhook, túnel local, mock.
2. **Domínio próprio com indício de não-produção** (média): dev/hml/homolog/staging/test/sandbox/uat/qa no nome.
3. **Domínio de fornecedor do cliente**: nem do cliente nem de teste; parceiro tecnológico (IA, BaaS, plataforma de conversação). Identificar pelo domínio não bater com a marca do cliente e pelo contexto. Se **100% dos eventos** vão só para ele, investigar se o dado chega ao cliente por repasse ou se o cliente também consulta o produto direto.
4. **Domínio da própria empresa fornecedora do produto**: **alerta técnico prioritário**, nunca classificação neutra. Pode ser configuração interna esquecida num cliente real ou repasse não documentado. Levar ao time de desenvolvimento antes de aprofundar a leitura.
5. **Domínio próprio, produção provável** (não confirmada).

## Passo 4 — Diferenciar sinais de entrega
- **Nenhuma tentativa:** mais provável fluxo não usado do que falha.
- **404:** endpoint fora do ar; resíduo de migração ou teste desativado.
- **400:** endpoint recusa o payload; bug endereçável do cliente.
- **500:** endpoint quebra ao processar; bug ativo, alerta mais urgente.
- **Saudável sem tentativa recente:** possível queda de atividade de negócio. Gera pergunta para CS ("o volume caiu?"), não pergunta técnica.

## Passo 5 — Ler o nome da URL como pista de negócio
Domínio e caminho costumam revelar o sistema de destino (originação, risco, agências). Com o mesmo evento em vários domínios, checar se os nomes sugerem propósitos diferentes (legítimo) ou se um está morto (resíduo) antes de classificar.

## Uso/valor/sucesso em webhooks
- **Uso ativo:** último disparo recente (dias, não meses).
- **Extração de valor:** webhook ligado a ação de negócio identificável pelo nome do endpoint.
- **Sucesso:** webhooks saudáveis + expansão no tempo (lotes de criação em datas espaçadas, cobrindo mais eventos/sistemas).

## Saída desta etapa
Tabela por cliente: amplitude, saúde, domínios classificados por ambiente e lista de "nunca disparou" com hipótese inicial (não usado vs. falha). Alimenta a seção 3 do cartão.
