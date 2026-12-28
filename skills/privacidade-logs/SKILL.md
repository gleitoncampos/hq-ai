---
name: privacidade-logs
description: "Use SEMPRE que um agente for ler log, state ou registro de produção — log da nuvem, OpenSearch, Graylog, Datadog, trilha de auditoria (CloudTrail), log de container —, montar consulta ou agregação sobre ele, ou reportar o que leu; e quando aparecer secret, IP, e-mail, identificador de usuário ou stack trace no resultado. NÃO use para dar veredito de privacidade ou LGPD (base legal, retenção, veredito por campo), que é da `privacidade-dados`."
---

# Privacidade operacional — reconhecer e não vazar

## Esta skill não dá parecer

Quem dá veredito de privacidade é a invisible-woman, com `privacidade-dados`, e nem esse parecer
é decisão jurídica final. Esta skill responde outra pergunta:

| | `privacidade-dados` (invisible-woman) | Esta skill |
|---|---|---|
| Pergunta | isto pode? base legal, retenção, veredito por campo | como manuseio isto sem vazar, e quando paro? |
| Entrega | `PARECER_PRIVACIDADE.md` | achado tratado + escalada quando for o caso |
| Autoridade | dá o veredito (com validação humana) | **nenhuma** — classifica e encaminha |

## Log de produção é presumido portador de dado pessoal

IP de origem, User-Agent (fingerprint), URI e query string (pior caso: e-mail, token, às vezes
documento de identificação em parâmetro), geo, e identificador de usuário em stack trace. Log de erro
de aplicação costuma carregar **mais** dado pessoal que log de WAF.

## Saída por achado, nunca por payload

O dado que entra em qualquer relatório é o mínimo que sustenta a conclusão. O IP sob diagnóstico
entra nomeado porque *é* a conclusão do trabalho — despejo de resultado de query, ou listagem além
do caso em diagnóstico, nunca. É o menor privilégio aplicado à **saída**, não só ao acesso.

⚠️ **Reporte que vira arquivo versionado (dossiê do projeto, `dossie-projeto`) não é destino para
linha de log** — seria retenção que ninguém decidiu, em lugar que ninguém classificou para isso.

## Minimização na entrada — o que a consulta traz já é exposição

Vale para o que entra no contexto vindo de log de aplicação, de serviço ou de auditoria — OpenSearch,
Graylog, CloudWatch Logs, Cloud Logging, CloudTrail, Datadog, log de container. Arquivo para onde o
log é redirecionado não conta; lê-lo depois conta. Relatório de conta (credencial, IAM) segue "Saída
por achado": cite a linha, não o relatório.

O resultado entra no transcript antes de qualquer relatório. A régua da saída vale para a entrada,
**desde a primeira consulta**:

- Conectividade se prova sem documento: `_cluster/health`, `_count`, `size: 0`.
- Comece por contagem ou agregação; traga linha só quando a contagem justificar, e só as que
  sustentam a conclusão.
- Linha que vem, vem projetada, sempre com lista de campos — no servidor: `_source` (OpenSearch),
  `fields` (Logs Insights, Graylog); no cliente, com limite: `--query` (AWS CLI), `--format` (Cloud
  Logging). Sem projeção (`tail`, `docker logs`, arquivo): filtro e limite. Zero depois de filtro no
  cliente sobre página truncada não prova ausência.
- Linha crua (`@message`, `message`, `full_message`, `CloudTrailEvent`) devolvida conta como documento
  inteiro: só depois da contagem, com filtro, nunca em teste de conectividade. Filtrar por ela pode.
- Header, cookie, `authorization`, token e corpo de requisição não entram na lista de campos nem na
  agregação — `terms` devolve o valor como chave, `top_hits` devolve o documento.
- Id de usuário, IP e geo podem ser chave de agregação, para debug: o reporte leva contagem e
  distribuição; valor, só o que é a conclusão ("Saída por achado"). E-mail, nome e documento não.

Campo sensível chegou mesmo assim: não leia, não repita, e reporte o nome do campo e onde apareceu.

## Dona única da regra de secret

Secret é tratado **só por nome de chave, nunca por valor** — nem truncado, nem mascarado à mão.
Comparação de repetição ou reuso é sempre por **hash**, nunca por conteúdo em claro. Outras skills
(como `leitura-logs`) referenciam esta regra em vez de repeti-la — regra escrita em um lugar só não
diverge com o tempo.

## Credencial nunca entra no comando

Vale para qualquer endpoint autenticado — fonte de log de aplicação, painel, API interna:

| Nunca | Por quê |
|---|---|
| usuário:senha ou token **literal** no comando (`-u user:senha`, header `Authorization` escrito à mão) | fica no `argv`, visível em `ps` para qualquer processo da máquina, e vai inteiro para o transcript |
| `-v`, `--verbose`, `--trace` | imprimem o header `Authorization`; com basic auth ele é usuário:senha em base64, reversível num comando |

A forma correta é a que o prompt indicar: arquivo de credencial que a ferramenta lê sozinha
(`--netrc-file`), ou variável já exportada no ambiente (`-u "$USUARIO:$SENHA"`). Não veio no
prompt: **pare e peça**, nunca invente um par literal para "testar se responde".

É a regra de secret acima aplicada ao comando, não ao relatório: lá, só o nome da chave; aqui, o
valor nunca é digitado.

## Gatilhos que PARAM o trabalho

- Dado saindo do contexto do incidente ou do caso em diagnóstico.
- Retenção a decidir (quanto tempo o achado deve viver onde está).
- Transferência para conta ou região de terceiro.
- A consulta deixando de ser "este caso" e virando varredura ampla.

Qualquer um destes: **para, não conclui, não contorna.**

## Escalada — caminho único

```
Apoio              : PARA ao encontrar questão de privacidade
     ↓               (devolve no relatório final: o achado, o campo, onde apareceu)
iron-man      : analisa, filtra, decide se procede
     ↓               aciona a invisible-woman direto com o PROBLEMA e a SOLUÇÃO técnica proposta;
                     a storm, se instalada, recebe como status
invisible-woman: parecer — PARECER_PRIVACIDADE.md
```

**Nenhum agente que lê log dá veredito de privacidade** — classifica e encaminha. Filtro sem rastro
é ponto cego: concluiu que o achado não precisa subir? Registre o quê e por quê.
