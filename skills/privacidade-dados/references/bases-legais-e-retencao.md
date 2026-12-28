# Bases legais, retenção e direitos do titular

## Bases legais — a regra dura

**Não deduza base legal.** É o erro mais comum e o mais perigoso: a dedução soa razoável e não deixa
rastro de que foi dedução. A base legal é, em regra, **decisão do controlador**. O papel aqui é
identificar se ela está declarada, não escolhê-la.

| Situação | Veredito |
|---|---|
| Base declarada em fonte confiável (contrato, aviso, documentação do controlador) | Registrar qual é e seguir |
| Base não declarada | **"Base legal não identificada — escalar"**. Não escrever a que parecer mais provável |
| Tratamento novo criado pelo próprio produto (ex.: telemetria própria) | O produto age como controlador; a base precisa ser decidida, e a decisão não é técnica: escalar |
| Dado sensível | Regime mais restrito. Consentimento, quando aplicável, é específico e destacado — não vale o genérico embutido em termo de uso |

**Consentimento não é a base padrão.** Pode ser revogado a qualquer tempo (o sistema precisa lidar
com isso), e consentimento sem opção real não vale.

## Consentimento em interface de outra marca

Quando a interface tem a marca do cliente corporativo, o titular pode nem saber que o produto existe.

- **Quem pede o consentimento, e em nome de quem?** Para o titular, é a marca que ele vê.
- **O aviso apresentado é de quem?** Se é a política do cliente, ela precisa cobrir o que de fato
  acontece — inclusive os subprocessadores.
- **Tratamento próprio** (telemetria, por exemplo) numa interface de outra marca: o titular não tem
  como saber. Não se resolve com texto miúdo: é ponto de escalonamento.
- **Onde fica o registro do consentimento** e como se prova depois que foi obtido.

## Retenção e eliminação (ex.: LGPD art. 18; GDPR art. 17)

**A regra que mais falha:** retenção não é só do banco principal. Deixar cópia no painel de analytics,
no bucket do provedor de armazenamento, no histórico do motor de IA, no log de aplicação ou no backup
**não é eliminação** — o dado continua existindo, sob controle de terceiro, com retenção própria que
ninguém configurou.

Todo veredito de retenção nomeia **todos** os destinos:

```markdown
| Dado | Destino | Retenção configurada | Caminho de eliminação | Confirmado? |
|---|---|---|---|---|
| ... | banco principal | ... | ... | sim/não |
| ... | armazenamento (provedor) | ... | ... | sim/não |
| ... | ferramenta de analytics | ... | ... | sim/não |
| ... | motor de IA (histórico) | ... | ... | sim/não |
| ... | log de aplicação | ... | ... | sim/não |
| ... | backup | ... | ... | sim/não |
```

Linha com "não" na última coluna é achado, não detalhe. Retenção indefinida por omissão é o padrão
silencioso de quase toda ferramenta terceira.

## Direitos do titular e a dívida que o tracking cria

Confirmação, acesso, correção, anonimização, portabilidade, eliminação: para cada um, a pergunta
técnica é **existe caminho para localizar todo o dado daquela pessoa, em todos os destinos?**

Tracking mal desenhado torna esses direitos inexequíveis de três formas:

1. **Identificador sem ponte controlada até a pessoa.** Não há como atender o pedido — e o dado
   continua pessoal, porque a ponte existe em algum lugar.
2. **Dado pessoal espalhado em propriedade de evento.** Nome dentro de propriedade qualquer é dado que
   ninguém sabe que está lá, em ferramenta não pensada para eliminação seletiva.
3. **Ferramenta sem eliminação por titular.** Saber disso **antes** de mandar dado pessoal para lá,
   não no dia do pedido.

Por isso a classificação de privacidade entra no plano de tracking desde o desenho: é mais barato não
mandar do que descobrir depois que não dá para apagar.
