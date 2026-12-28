# Cartão de saúde — [NOME DO CLIENTE]

> **Vive fora da skill.** Um documento por cliente, atualizado a cada nova informação (dado técnico ou descoberta externa), nunca recriado do zero. Toda informação carrega etiqueta de origem: `(dado — webhooks)`, `(dado — chamados)`, `(dado — uso de API)`, `(confirmado via CS)`, `(relato do cliente)`, `(inferência a confirmar)`.
>
> **Não constrói jornada.** Hipótese de jornada e pontos a validar pertencem ao artefato de `jornada-cliente`; se já existem, referenciar por link, nunca duplicar.

## 0. Nota metodológica

Quais fontes já alimentaram este cartão (ex.: "só webhooks" / "webhooks + chamados" / "webhooks + confirmação de CS"). Mostra o que falta cobrir.

## 1. Identificação

- **Cliente:**
- **Cliente desde:** *(data de assinatura do contrato; base do Eixo 1, não a primeira integração)*
- **Plano/segmento:** *(quando disponível; costuma vir de CS/comercial, não de dado técnico)*
- **Integrações configuradas:** *(datas/lotes de cada fonte)*

## 2. Eixo 1 — Tempo de casa

**Duração:** *(a partir de "Cliente desde")*

Fato/contexto, sem classificar alto ou baixo.

## 3. Eixo 2 — Saúde técnica

### 3a. Webhooks
**Configurados [X] de [N] eventos possíveis** *(dado — webhooks)*

**Faltam por completo:**
-

**Já disparou pelo menos uma vez:**

| Evento | Situação |
|---|---|
| | |

**Nunca disparou:**

| Evento | Domínio configurado | Hipótese (não usado / falha) |
|---|---|---|
| | | |

### 3b. Ambiente

| Domínio | Classificação de ambiente | Situação |
|---|---|---|
| | | |

*Narrativa: histórico de criação, hipótese de migração, webhooks presos em domínio morto.*

### 3c. Chamados
*(sem fonte ainda. Quando existir: chamados vinculados ao cliente, bug recorrente vs. pedido de evolução, param ou escalam.)*

### 3d. Critérios e estágio
- **Uso ativo:**
- **Extração de valor:**
- **Sucesso:**

**Estágio atual:**

## 4. Eixo 3 — Sofisticação organizacional

- **Trilha:** manual / via API / mista
- **Recursos avançados em uso:**
- **Módulos de API usados:** *(de [N] possíveis)*
- **Relato externo:** *(CS, cliente, relatório; com etiqueta de confiança própria)*

**Nível:** alto / baixo — **motivo/evidência:** *(nunca deixar o nível sem justificativa)*

## 5. Leitura conjunta dos três eixos

*Os três lado a lado. Não julgar se a combinação é preocupante; só registrar o fato, ex.: "tempo de casa alto + eixo técnico baixo".*

## 6. Informações de origem externa (conversa, pesquisa, CS)
*(registro bruto, em tópicos, sempre com etiqueta de origem e data. Preserva a fonte; não substitui a leitura dos eixos.)*
-

## 7. Achados de produto
*(se algo deixar de ser sobre este cliente e virar achado de produto, ver o teste em `achados-de-produto.md` e registrar lá.)*

## 8. Próximos passos deste cliente
- [ ]
