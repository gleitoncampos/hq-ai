# Subprocessador e transferência internacional

## A premissa que quase toda análise erra

Se os provedores são escolhidos por configuração do cliente (com fallback automático quando o
primário falha):

1. **A resposta é por configuração, não por produto.** "O produto usa o provedor X" erra na premissa.
   A pergunta é "esta configuração, hoje, usa quais provedores em cada categoria?"
2. **Fallback é subprocessador ativo.** Se não está no contrato e no aviso, o problema aparece
   exatamente no dia da falha do primário, e ninguém percebe.
3. **Configuração muda sem deploy.** Parecer sem data e sem escopo de configuração envelhece em
   silêncio.

## Categorias a mapear (incluindo fallback)

| Categoria | O que trata |
|---|---|
| **Biometria facial** | dado sensível |
| **Transcrição** | conteúdo integral do que foi falado |
| **Motor de IA / LLM** | transcrição, resumo, score — frequentemente provedor estrangeiro |
| **Armazenamento** | mídia bruta; nuvem estrangeira ou local |
| **Vídeo / telefonia** | fluxo em tempo real |
| **Analytics / telemetria** | evento, propriedade, IP, user agent |

## Checklist por subprocessador

- [ ] **Está no contrato** com o controlador, nominalmente ou por categoria com direito de substituição?
- [ ] **Existe DPA** com o provedor, e ele cobre a finalidade em questão?
- [ ] **Onde o dado fica** e **onde é processado** — não é a mesma pergunta.
- [ ] **O provedor tem subprocessadores próprios?** O segundo degrau raramente aparece na análise.
- [ ] **O dado treina modelo do provedor?** Para motor de IA, é a pergunta que mais muda o veredito.
- [ ] **Retenção do provedor** e caminho de eliminação sob demanda?
- [ ] **⚠️ O aviso de privacidade do controlador declara esse subprocessador?**

O último item é o que mais falta. Contrato e aviso são documentos diferentes, mantidos por pessoas
diferentes, e desincronizam. **Contrato que permite + aviso que não menciona = problema real** — não
para resolver sozinho: sinalizar ao controlador, que responde perante o titular.

## Transferência internacional (ex.: LGPD art. 33; GDPR cap. V)

Há transferência sempre que o dado sai do país (ou do espaço jurídico aplicável) — inclusive quando
sai só a transcrição, o resumo ou o embedding. **Derivado de dado pessoal continua pessoal.**

1. **Identificar se há saída.** Provedor de LLM e nuvem estrangeira são os casos típicos. Verificar a
   região configurada, não a sede do provedor.
2. **Identificar o instrumento** que autoriza aquela transferência específica.
3. **Sem instrumento identificado, o veredito é escalar** — não "provavelmente coberto pelo contrato".
4. **Registrar** qual dado sai, para onde, por qual provedor e com qual instrumento.

## Registro no parecer

Uma tabela por configuração avaliada, com data:

```markdown
### Subprocessadores — configuração <identificador não nominal> — levantado em <data>

| Categoria | Primário | Fallback | Sai do país? | Instrumento | Declarado no aviso? |
|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... |

**Reavaliar quando:** mudar a configuração, entrar provedor novo, ou em <prazo>.
```

Não registrar nome de cliente neste material — usar identificador não nominal.
