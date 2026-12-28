---
name: saude-cliente
description: Use quando um cliente já terminou a implantação, existe telemetria real para ler (webhooks, uso de API, chamados no tracker de tarefas) e alguém pergunta se a operação dele está saudável ou madura, se a integração está frágil, ou quão sofisticado é o uso para o tempo de casa que ele tem. Também antes de uma mudança no produto, para saber quais dos clientes afetados estão frágeis o bastante para precisar de aviso. NÃO use para montar hipótese de jornada (`jornada-cliente`), para decidir estágio comercial ou ação sobre o cliente (`ciclo-vida-cliente`), nem para cliente ainda em implantação ou leitura de documento pré-implementação.
---

# Saúde de cliente

## Norte fixo

A operação de um cliente já em produção está saudável e madura? Nunca um veredito único: três eixos lado a lado, porque um placar só esconderia justamente os casos em que os eixos contam histórias diferentes (ex.: antigo mas imaturo).

## Quando usar

Só depois que a implantação terminou e existe telemetria real para ler. Documento pré-implementação não é fonte. Implantação e jornada são insumo, não algo que esta leitura reconstrói do zero.

## Quem consome esta leitura

- **Ciclo de vida e acompanhamento contínuo do cliente** (`ciclo-vida-cliente`): consumidor principal. Esta skill não aciona nada sozinha; entrega diagnóstico, e quem decide estágio/ação é a leitura de ciclo de vida.
- **Jornada, em paralelo, antes de mudança no produto.** Mesmo gatilho, pergunta diferente: `jornada-cliente` responde quem a mudança afeta; esta skill responde quem, dentre os afetados, está frágil o bastante (saúde técnica ou sofisticação baixa) para precisar de aviso ou suporte extra antes da mudança.
- **Confirmação secundária para a jornada:** se a leitura técnica encontra sendo de fato chamado um endpoint que a jornada registrou como "relatado pelo cliente", sinalizar para a jornada subir a confiança daquele passo. Esta skill só sinaliza; quem atualiza a jornada é a skill dela.

## Regra de privacidade (não negociável)

Arquivos desta skill nunca contêm nome de cliente. O nome vive fora dela (no cartão e no que for gravado a partir da leitura). Prestes a gravar nome em `references/`? Pare.

## Fontes de dado

| Dado | Referência |
|---|---|
| Webhooks | `references/fontes/webhooks.md` |
| Chamados no tracker de tarefas | sem arquivo ainda |
| Uso de API / relatórios | sem arquivo ainda |
| Conversa/pesquisa | sem arquivo: direto para o cartão, como relato externo |

Sem referência para o tipo: aplicar raciocínio genérico e sugerir criar o arquivo em `references/fontes/`.

## Os três eixos (sem placar único)

Mutáveis a cada consulta: a skill não guarda leitura passada, reavalia os sinais do momento. Divergência entre eixos (ex.: antigo + técnico baixo) é só apresentada lado a lado, nunca julgada como preocupante, porque falta marco/critério para isso.

**1. Tempo de casa.** Contado desde a assinatura do contrato, nunca desde a primeira integração. Reportado como duração/fato, sem classificar alto/baixo.

**2. Saúde técnica.** Checar os três critérios objetivamente antes de concluir, para evitar leitura por impressão ("parece maduro"):
- **Uso ativo:** atividade recente e recorrente, não pontual. Um disparo isolado há meses não conta, mesmo que saudável na época.
- **Extração de valor:** a integração está ligada a uma ação de negócio real e identificável do cliente (libera pagamento, atualiza status, notifica equipe), não é configuração parada sem consequência prática.
- **Sucesso:** ausência de gap técnico aberto e não resolvido (endpoint morto, erro de entrega recorrente sem correção) **+** evidência de evolução ao longo do tempo.

Depois, situar o estágio:

| Estágio | Sinal característico |
|---|---|
| **Pré-integração** | Cliente ativo no produto, sem nenhuma integração configurada |
| **Implantação** | Primeira(s) integração(ões) recente(s), ainda sem histórico consistente |
| **Operação estável** | Uso saudável e recorrente, sem gap técnico aberto |
| **Expansão** | Crescimento ao longo do tempo (mais eventos, mais sistemas, mais volume) |
| **Risco/estagnação** | Uso saudável mas sem evolução há muito tempo, ou gap conhecido não corrigido, ou conta inativa com integração ainda ativa |

Este estágio é do eixo técnico, não o estágio comercial de `ciclo-vida-cliente`. Quando houver fonte de chamados, somar o sinal: chamados vinculados ao cliente, bug recorrente vs. pedido de evolução, se param ou escalam.

**3. Sofisticação organizacional.** O quanto o cliente, como organização, tem estrutura/autonomia para operar sozinho. Sinais: trilha via API vs. manual; uso de recursos avançados do produto; volume e variação dos módulos de API usados (de quantos existem); relato externo com etiqueta de confiança própria. Saída **alto/baixo nunca sozinha**: sempre com o motivo/evidência que sustenta o nível. Abrangência interna (quantidade de usuários ou unidades cadastradas) fica de fora, por decisão explícita.

## O cartão do cliente (documento vivo, fora da skill)

Molde: `references/cartao-modelo.md`. Checar se já existe antes de criar: atualizar, nunca recriar. Toda informação carrega etiqueta de origem: `dado — [fonte]` / `confirmado via CS` / `relato do cliente` / `inferência a confirmar`.

## Passo a passo

1. Identificar a fonte, carregar `references/fontes/<tipo>.md`, extrair sinais.
2. Checar se já existe cartão do cliente: atualizar, nunca perder o que já havia.
3. Calcular os três eixos, cada um com sua própria evidência, sem comprimir num veredito.
4. Checar `references/catalogo-padroes.md` antes de fechar qualquer leitura como fato: pode já ser padrão conhecido.
5. Achado sobre o **produto** (não o cliente): tirando o nome do cliente, ainda serve para outro? É sobre o produto? Sim às duas: registrar em `references/achados-de-produto.md`.

## O que não entra nesta skill

Nome de cliente em `references/` · hipótese de jornada (`jornada-cliente`) · validar com CS toda inferência · achado válido só para um cliente, sem generalização. Esses ficam no cartão, nunca no catálogo.
