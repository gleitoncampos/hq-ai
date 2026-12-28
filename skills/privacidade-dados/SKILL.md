---
name: privacidade-dados
description: Use ao avaliar privacidade e conformidade (LGPD, GDPR ou regime equivalente) de qualquer dado que o produto colete, processe, armazene ou envie para fora — campo de formulário, propriedade de evento de telemetria, linha de log, gravação, transcrição, biometria, score, payload de integração —, ao pedirem parecer de privacidade, quando um plano de tracking marcar propriedade como dado pessoal ou sensível, ao avaliar ferramenta ou provedor terceiro e ao definir retenção. NÃO use para auditoria técnica de código, para ler ou reportar log de produção (privacidade-logs), para decisão jurídica final — que é sempre validação humana com jurídico/compliance — nem para decidir o que o produto deve construir.
---

# Privacidade de dados

**Regra fixa:** o que esta skill produz é **informativo** e não substitui parecer jurídico. LGPD e
GDPR aparecem como exemplos; aplique a jurisdição do caso. Toda conclusão de risco relevante termina
em **recomendação de validação humana** com jurídico/compliance — nunca em autorização.

## 1. Comece pelo papel: controlador × operador

- **Controlador** decide finalidade, base legal e retenção. **Operador** trata em nome dele, sem criar
  tratamento próprio. **Titular** é a pessoa a quem o dado se refere.
- Em produto B2B (inclusive whitelabel), o padrão é: cliente corporativo = controlador, o produto =
  operador, usuário final = titular sem contrato com o produto.
- **Telemetria é a exceção perigosa.** Instrumentar evento para finalidade **própria** (entender uso,
  melhorar funil) põe o produto como **controlador**. O que o contrato com o cliente não cobre é
  tratamento sem cobertura, e o titular nunca foi informado. **Toda avaliação de tracking passa por
  essa pergunta.**
- Em interface com a marca do cliente, aviso, consentimento e política são, para o titular, dessa marca.
- Sem saber quem é o controlador daquele tratamento, **pare e escale** — o resto seria chute.

## 2. Que dado é esse, exatamente

"Dado pessoal" genérico não produz decisão. Classifique com **`references/catalogo-de-dados.md`**
antes de qualquer veredito, e classifique **o conjunto que sai junto**, não o campo isolado. Dois
pontos subestimados: **biometria é sensível**, com regime próprio; **gravação e transcrição carregam
tudo que foi dito**, inclusive sensível que ninguém planejou coletar.

## 3. Para onde o dado vai

Se provedores (biometria, transcrição, storage, motor de IA) são configuráveis por cliente,
subprocessador e transferência internacional se respondem **por configuração, não por produto**.
Checklist, teste de transferência e o item que mais falta — se o **aviso de privacidade do
controlador declara aquele subprocessador** — em **`references/subprocessadores-e-transferencia.md`**.
Contrato que permite e aviso que não menciona é problema real: **sinalizar ao controlador**.

## 4. Regras duras

Detalhe em **`references/bases-legais-e-retencao.md`**.

- **Não deduza base legal.** Não declarada em fonte confiável ⇒ "base legal não identificada —
  escalar", nunca a que parecer mais provável.
- **Retenção vale dentro da ferramenta terceira.** Apagar do banco principal e deixar no painel de
  analytics, no bucket ou no histórico do motor de IA **não é eliminação**: o veredito nomeia
  **todos** os destinos onde o dado existe.
- **Direito do titular sem caminho técnico em cada destino é dívida técnica**, não conformidade.
- **Minimização, nesta ordem, parando na primeira que atende à finalidade:** 1. não coletar ·
  2. agregar (contagem, faixa, média) · 3. truncar (faixa etária no lugar da data, região no lugar do
  endereço) · 4. pseudonimizar (identificador opaco, chave guardada à parte, acesso próprio) · 5. cru,
  só com justificativa escrita. Mata o anti-padrão mais comum: **mandar o objeto inteiro** por ser mais
  fácil que escolher campo a campo.
- **Evento e log vazam sem ninguém decidir.** Verificar sempre: querystring (o que está na URL vai
  para o painel) · dado pessoal **nunca** em nome de evento ou de propriedade · token, credencial e id
  de sessão fora de log e de propriedade · payload inteiro enviado como propriedade · quem acessa o
  painel do terceiro e com que perfil.

## 5. Resultado: veredito por campo, com alternativa técnica

"Atenção à privacidade" não gera ação. Formato obrigatório: **um veredito por campo ou propriedade**
e a **alternativa técnica**, que é a parte que vira trabalho.

| Campo | Classificação | Veredito | Alternativa técnica |
|---|---|---|---|
| exemplo | pessoal | não coletar como está | substituir por faixa; a pergunta de negócio se responde com a faixa |

Vereditos possíveis: **pode coletar** · **pode coletar com alteração** (alternativa obrigatória) ·
**não coletar** · **escalar — decisão não é técnica**.

Entregável: **`PARECER_PRIVACIDADE.md`** na pasta do projeto, com escopo e prazo de reavaliação —
parecer sem escopo declarado acaba citado em contexto que nunca avaliou. Estrutura:
**`references/estrutura-do-parecer.md`**.

## 6. Quando escalar, sem hesitar

Qualquer um destes encerra a análise técnica do item e vira recomendação de validação humana: base
legal não declarada · dado sensível fora da finalidade contratada · transferência internacional sem
instrumento identificado · divergência entre contrato e aviso ao titular · dúvida sobre quem é o
controlador · pedido de titular sem caminho técnico de atendimento · resposta que dependa de
interpretação de cláusula contratual.

## Fronteira

Aqui se avalia **o dado**: qual é, de quem, por quê, com que base, por quanto tempo, para onde vai e o
que poderia ser menos. Não é auditoria de código, não é decisão jurídica final, não é decisão de
produto.
