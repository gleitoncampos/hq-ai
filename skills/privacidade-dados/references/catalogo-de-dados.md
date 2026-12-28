# Catálogo classificado de dados comuns

Ponto de partida para classificar. Se o produto trata dado fora desta lista, classifique pelo mesmo
critério e registre.

**Classificação:** `pessoal` = identifica ou torna identificável uma pessoa natural · `sensível` =
categoria com regime jurídico próprio e mais restrito (ex.: LGPD art. 5º, II; GDPR art. 9) · `não
pessoal` = não identifica nem isolado nem combinado.

**Regra de combinação:** dado não pessoal vira pessoal quando combinado com outro que identifica.
Metadado isolado não identifica; amarrado ao identificador do titular, identifica. Classifique **o
conjunto que sai junto**.

## Mídia e derivados

| Dado | Classificação | O que muda |
|---|---|---|
| **Gravação de vídeo** | pessoal, **contém sensível em potencial** | Imagem e voz identificam. A gravação carrega **tudo que foi dito e mostrado**, inclusive sensível que nenhum formulário pediu. Não se sabe o conteúdo sem processar |
| **Gravação só de áudio** | idem | Se a política de gravação é configurável (completa / só áudio / desligada), verificar qual está ativa **na configuração em questão** |
| **Transcrição** | pessoal, mesmo risco da gravação | Torna o falado pesquisável e indexável. O risco aumenta: texto é fácil de varrer, copiar e vazar |
| **Diarização** | pessoal | Vincula trecho a pessoa |
| **Resumo, tag de sentimento** | pessoal, derivado | Derivado de dado pessoal continua pessoal. Sentimento é inferência sobre a pessoa |

## Biometria

| Dado | Classificação | O que muda |
|---|---|---|
| **Biometria facial** | **sensível** | Não é "foto": é template biométrico. Não se troca como senha — comprometido, é permanente |
| **Prova de vida (liveness)** | **sensível** | Mesma natureza |
| **Comparação facial (face match)** | **sensível** | Idem, e produz decisão sobre a pessoa |
| **Voz** | **sensível quando usada para identificar** | Voz em gravação é pessoal; voz como identificador biométrico é sensível. A finalidade decide |

Se biometria é recurso opcional, a presença dela é pergunta **por configuração, não por produto**.

## Identificação e documento

| Dado | Classificação | O que muda |
|---|---|---|
| **Documento de identificação** | pessoal | Identificador forte e permanente. Nunca serve de identificador técnico de sessão ou evento |
| **Resultado de validação de documento** | pessoal | Inclui divergência, que é informação sobre a pessoa |
| **Nome, e-mail, telefone, endereço** | pessoal | Nunca em nome de evento, nome de propriedade ou querystring |
| **Dado de formulário** | varia — campo a campo | Formulário configurável muda por cliente: não há classificação fixa; há a obrigação de classificar o formulário daquela configuração |

## Avaliação e inferência

| Dado | Classificação | O que muda |
|---|---|---|
| **Score / nota de risco** | pessoal, **inferência** | Julgamento automatizado sobre a pessoa. Decisão tomada só com base nele levanta decisão automatizada e direito a revisão (LGPD art. 20; GDPR art. 22) |
| **Score de desempenho de atendente** | pessoal **do atendente** | Titular é o trabalhador. Avaliação de desempenho por IA tem sensibilidade própria e costuma ser esquecida |
| **Adesão a roteiro, tag** | pessoal do atendente | Mesma observação |

## Metadado e telemetria

| Dado | Classificação | O que muda |
|---|---|---|
| **Duração, horário, posição na fila, motivo de desconexão** | não pessoal **isolado** | Vira pessoal amarrado ao identificador do titular — o caso normal em telemetria |
| **Identificador anônimo de sessão** | pessoal (pseudonimizado) | Pseudonimizado **não** é anonimizado: havendo caminho de volta à pessoa, é pessoal |
| **IP e user agent** | pessoal | Frequentemente capturado pela ferramenta terceira sem ninguém pedir |
| **Agregado irreversível** | não pessoal | Só se a agregação é irreversível de verdade. Contagem de 1 não agrega nada |

## Duas armadilhas

1. **O titular nem sempre é o usuário final.** Atendente e operador também são titulares, e o dado
   deles (avaliação, score, transcrição do que falaram) tem sensibilidade própria, inclusive na
   relação de trabalho. Análise que só olha o usuário final está metade feita.
2. **A configuração muda o catálogo.** Se biometria, motor de IA, política de gravação e formulário
   são configuráveis, a pergunta correta nunca é "o produto coleta X?", é "esta configuração coleta
   X?" — e a resposta muda sem alteração de código.
