# Estrutura obrigatória do `PARECER_PRIVACIDADE.md`

Fica na pasta do projeto. **Parecer sem escopo declarado é citado depois em contexto que nunca
avaliou.** O cabeçalho é o que impede o parecer de virar autorização genérica.

## Cabeçalho

```markdown
# Parecer de Privacidade — <objeto avaliado>

> **Este documento é informativo e não substitui parecer jurídico.** Os itens marcados como
> "escalar" exigem validação humana com jurídico/compliance antes de qualquer implementação.

**Objeto:** <o que foi avaliado — quais campos, eventos, fluxo>
**Fora do escopo:** <o que NÃO foi avaliado, explicitamente>
**Jurisdição considerada:** <ex.: LGPD, GDPR>
**Configuração considerada:** <identificador não nominal, ou "genérico — ver ressalva">
**Papel do produto neste tratamento:** operador / controlador / misto — com justificativa
**Data:** <data>
**Reavaliar quando:** <gatilhos: mudança de configuração, provedor novo, campo novo>
  **e no máximo em:** <prazo>
```

**"Fora do escopo" é obrigatório e não fica vazio**: impede que o parecer sobre três campos seja lido
como aprovação do fluxo inteiro.

## Corpo — veredito por campo

```markdown
## Vereditos

| Campo / propriedade | Classificação | Base legal | Veredito | Alternativa técnica |
|---|---|---|---|---|
| `wait_seconds` | não pessoal | — | pode coletar | — |
| `user_document` | pessoal | não declarada | **escalar** | — |
| `full_address` | pessoal | contrato do controlador | pode coletar com alteração | truncar para região; a pergunta de negócio ("de onde vêm os atendimentos") se responde com região |
| `form_payload` | varia por configuração | — | **não coletar como está** | trocar o objeto inteiro por lista explícita de campos, cada um classificado |
```

| Veredito | Significa |
|---|---|
| **pode coletar** | segue como está |
| **pode coletar com alteração** | alternativa **obrigatória**; é o que vira tarefa |
| **não coletar** | como está, não vai; se houver caminho, está na alternativa |
| **escalar — decisão não é técnica** | análise encerrada no item; validação humana necessária |

**Veredito sem alternativa técnica, quando ela é possível, está incompleto.** Sem ela o parecer só
bloqueia e não destrava.

## Seções obrigatórias além da tabela

```markdown
## Papel na cadeia
<controlador × operador para este tratamento, e o que muda por isso>

## Destinos do dado
<tabela de subprocessadores — ver references/subprocessadores-e-transferencia.md>

## Retenção e eliminação
<tabela por destino — ver references/bases-legais-e-retencao.md>

## Itens escalados
<cada item "escalar" com a pergunta exata para jurídico/compliance>

## Ressalvas
<o que não foi possível verificar e por quê — documento inacessível, configuração não confirmada,
provedor sem informação pública>
```

**Itens escalados** carregam a pergunta, não o tema. "Verificar a conformidade do tratamento" não é
pergunta; "esta configuração tem instrumento de transferência internacional que cubra o envio de
transcrição ao provedor de LLM?" é.

**Ressalvas** existem porque parecer que omite o que não foi verificado é lido como se tudo tivesse
sido verificado.
