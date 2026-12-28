# Etapas do ciclo de vida — tabela de consulta

Seis etapas, por produto contratado. Cada etapa consulta a leitura dona (quando existe), não recomputa.

| # | Etapa | O que cobre | Fonte |
|---|---|---|---|
| 1 | **Atração / Descoberta** | Cliente identifica a necessidade; primeiro contato comercial | RevOps |
| 2 | **Consideração e Teste** | Avaliação técnica, POCs, rodadas de teste | RevOps + o que for relatado tecnicamente (ex.: erro encontrado em POC) |
| 3 | **Aquisição** | Formalização de contrato, liberação de acesso, regras de negócio; tempo até fechar é métrica relevante | RevOps |
| 4 | **Onboarding e Adoção** | Implementação, ambientação, treinamento; tempo e gargalos | Leitura de onboarding do produto, quando existir |
| 5 | **Retenção e Suporte** | Uso contínuo, chamados, estabilidade, indicadores. Renovação (mesmo com condições novas) é checkpoint dentro desta etapa, nunca etapa nova nem fechamento | `jornada-cliente` + `saude-cliente` + leitura de relacionamento, quando existir |
| 6 | **Encerramento** | Cancelamento efetivo do contrato daquele produto, com motivo. Fecha só a linha daquele produto; o cliente continua ativo se mantiver outro produto | A definir (CS, comercial, contrato) |

## Notas

- Etapas 1-3 e 6 não têm leitura dona.
- Etapas 4-5 são consulta e resumo do que a leitura dona já produziu, nunca recomputação.
