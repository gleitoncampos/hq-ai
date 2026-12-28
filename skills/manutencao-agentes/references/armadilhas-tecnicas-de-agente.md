# Armadilhas técnicas já medidas em `tools:`, `Agent()` e afins

Modos de falha silenciosa, cada um já custou depuração real.

⚠️ **A numeração é identificador estável e nunca se recicla.** Armadilha retirada deixa **lacuna**
— o número não volta a ser usado e os seguintes não descem. Estes números são citados em agentes,
skills e fora do repositório, onde ninguém vai atualizá-los (armadilha 15).

## 1. `tools:` com prosa ou id inventado não se grava

Nome de tool é o nome literal; MCP vem com id real de servidor. Prosa ("acessa o e-mail") no lugar
do nome é bloqueante. Id que não veio: o arquivo não é gravado e registra-se a falta — nunca inventar.

⚠️ **Tool de MCP que não resolve NESTA máquina não é defeito.** O pacote é distribuído: o servidor
pode existir na máquina de quem usa o agente. Auditoria que remove tool por não achar o servidor
localmente tira capacidade de quem tem. O defeito é **id inventado**, nunca ausência local — e a
diferença se confirma perguntando a quem opera, não pela configuração local.

## 3. Deny de servidor MCP é nominal, tool por tool — nunca wildcard do servidor inteiro

`deny` vence `allow`. Negar o servidor inteiro por wildcard derruba também as tools de leitura que
o agente deveria manter. A lista de negadas entra nominal, uma por uma.

## 4. Servidor MCP "conectado" não prova que a tool existe para o agente

Conector conectado não garante que a tool está na superfície do agente. Conferir o roster de tools
realmente exposto antes de escrever `tools:` com um MCP. Cuidado com nome de tool repetido em
servidores diferentes (ex.: `list_events` num servidor de sessão e num de calendário).

## 5. Conector hospedado tem DUAS formas de nome, e cada cliente só entende uma

O mesmo conector aparece com nomes diferentes conforme o cliente: no terminal, forma por nome
(`mcp__<nome_do_conector>__<tool>`); no app de desktop, forma por id (`mcp__<uuid>__<tool>`). O nome
do conector no `tools:` nem sempre repete o nome da tela — confira na listagem de tools da sessão.

**O conserto é declarar as duas formas lado a lado** no mesmo `tools:`. Cada cliente fica com a que
entende e descarta a outra. Não entra servidor novo nem credencial; só cresce o `tools:`.

⚠️ **As duas formas não são duplicata. Apagar uma desliga a ferramenta em metade dos clientes**, sem
erro. Ao revisar `tools:` com entradas que parecem repetidas, confira a forma antes de "limpar".

Troca de versão de conector (endpoint novo) é **servidor novo**, com id e nome próprios: meça a
operação real no novo antes de tirar o velho de qualquer agente, e lembre que reautorizar o conector
pode mudar o id gravado nos `tools:`.

### Por que a falha é silenciosa, e como testar

O cliente descarta a forma que não reconhece **sem avisar**. O erro só aparece quando **nenhuma**
tool resolve (`would be spawned with zero tools — refusing`). Como quase todo agente tem `Read` ou
`Write` junto, ele roda sem o conector, parecendo saudável. O defeito tem esta cara: uma passada de
"limpeza de legibilidade" troca ids pela forma de nome, e o agente roda sem os conectores no app.

**Teste de verdade:** agente descartável com `tools:` contendo **só** a entrada de MCP. Sem outras
tools, o erro fica barulhento.

Servidor MCP **local** (não hospedado) pode ter regra de nome própria — conferir antes de publicar.

## 6. Gravar arquivo do pacote em Windows troca o fim de linha

O pacote é **LF**. Python em modo texto no Windows converte LF em CRLF na escrita, sem aviso: editar
uma linha por script grava o **arquivo inteiro em CRLF**, e o diff de todas as linhas esconde a
mudança real.

**Ao gravar por script:** escrever bytes, ou passar `newline="\n"`. Nunca confiar no modo texto
padrão. **Ao conferir tamanho contra o teto do `SKILL.md`:** medir **em disco**
(`os.path.getsize`), não a string em memória — com CRLF a string é menor que o arquivo em uma
unidade por linha, e um arquivo acima do teto passa na conta errada.

## 7. Agente fixado por pasta não é herdado, e a sessão sem ele *interpreta* o agente

`.claude/settings.json` com `{"agent": "<nome>"}` vale **só na pasta em que a sessão abriu**. Pasta-mãe
não é herdada: `CLAUDE.md` sobe a árvore; `settings.json` não. Marcador barato da não-herança: hook
no `settings.json` da pasta-mãe não dispara em sessão aberta na subpasta.

A falha não parece defeito: sem a chave, a sessão genérica lê o `CLAUDE.md`, vê o nome do agente e
**assume o papel** — responde pelo nome, segue o protocolo, entrega trabalho plausível. Só não
carrega o arquivo do agente: sem skills pré-carregadas e sem restrição de tool. Com a chave, o
arquivo carrega, mas o `skills:` não (armadilha 17).

**O indicador de effort não serve de teste** (o app pode usar o `model`/`effort` do seletor). O teste
é o transcript (`~/.claude/projects/<slug>/<sessão>.jsonl`):

- sessão do agente: tem `"agentSetting":"<pacote>:<nome>"` — é a prova;
- persona: sem `agentSetting`;
- `addedTypes` é sinal secundário e depende do `Agent` do agente fixado (lista → só esses nomes;
  sem `Agent` → não aparece; `Agent` sem lista → registro inteiro, igual à persona);
- confirmação: chamada bem-sucedida de tool que o frontmatter não concede só acontece em persona.

Conserto: um `settings.json` por pasta, copiado de um molde, e a criação de pasta passa a incluí-lo.

## 8. Description se mede em BYTES, não em caracteres — e o teto derruba em silêncio

Teto de `description` = **1024 bytes UTF-8**, em agente e skill. Em português, acento, `—` (3 B) e
`→` custam mais de um byte; o excedente costuma passar de uma dezena de bytes por description.
**Acima do teto o item é ignorado em silêncio**, sem aviso na lista.

Medir **antes de gravar** e mostrar o número. Alvo ≤ **975 B** — description no limite exato não
sobrevive à próxima edição.

```bash
python3 -c "
import sys
for f in sys.argv[1:]:
    raw=open(f,encoding='utf-8').read()
    if not raw.startswith('---'): continue
    fm=raw[3:raw.index(chr(10)+'---',3)].split(chr(10))
    for i,l in enumerate(fm):
        if l.startswith('description:'):
            d=l[12:].strip()
            if d in ('>-','>','|','|-'):
                d=' '.join(x.strip() for x in fm[i+1:] if x.startswith(' '))
            elif d[:1] in ('\"',\"'\") and d[-1:]==d[:1]: d=d[1:-1]
            b=len(d.encode('utf-8'))
            print('%-40s %5d chars %5d bytes %+5d'%(f,len(d),b,1024-b)); break
" <arquivos .md>
```

Passando do teto, comprimir: sai primeiro justificativa, exemplo e parêntese que já existam no corpo
— **gatilho e exclusão nunca saem**. Antes de tirar algo, confirmar por `grep` que está no corpo.

## 9. `": "` na description sem aspas não parseia em YAML estrito

Escalar simples de YAML não admite dois-pontos-espaço. Description com `": "` ("Use para: criar…")
só é válida **entre aspas** (simples se houver aspas duplas dentro, e vice-versa) ou em bloco `>-`.
Se o carregador for estrito, é segunda causa de item ignorado, independente de tamanho. Conferir com
um parser YAML estrito na mesma passada da medição de bytes.

## 10. Nome curto em `Agent()` não resolve em sessão com chefe fixado

O harness registra agente de pacote como `<pacote>:<nome>`. Em sessão com `{"agent": "<chefe>"}`, o
`Agent()` do frontmatter vira allowlist casada contra esse registro: nome curto não casa, a
interseção resolve vazia e **todo** despacho daquele agente falha — embora ele carregue e responda.

**A forma que resolve é `Agent(<pacote>:<nome>)`**, com o prefixo igual ao `name` do manifesto do
pacote, inclusive para agente do mesmo pacote. O valor de `"agent"` no `settings.json` segue curto.
Sem chefe fixado a allowlist não filtra — por isso o defeito não aparece em teste em pasta solta.

**Entrada que não resolve é descartada sozinha e não derruba a lista.** Qualificar nome de domínio
não instalado é seguro.

### O alerta de método

`Agent type '<nome>' not found. Available agents: none` é **invariante ao nome**: registro vazio e
interseção vazia devolvem a mesma mensagem, inclusive para nome inventado. **Controle negativo com
nome inventado não separa as hipóteses.** O teste que separa: despachar o mesmo nome **de uma pasta
sem chefe fixado**. Respondeu ali e falhou sob o chefe, é a allowlist. Correção em cache do pacote
não dura — a atualização seguinte reescreve; corrija no repositório.

## 11. Capacidade provada num contexto não vale no contexto em que o código roda

Você prova que a ferramenta existe **na sua sessão**, com suas permissões, e conclui que existe
**onde a coisa vai rodar**. O segundo ambiente é sempre o mais apertado (forma geral das 4 e 7).

Fora do arquivo de agente: robô de CI roda com o token do workflow, não com o de quem escreveu o
script. Suíte verde local **não prova** permissão em execução automática. Falta de permissão sai
como erro de API (`Resource not accessible by integration`), e o diagnóstico começa procurando
defeito no código correto.

⚠️ **O teste que vale roda no contexto restrito, uma vez, antes de confiar.** Agente: descartável
com `tools:` só do que se quer provar. Automação: a primeira execução real, lida na íntegra. **Ao
aprovar `tools:`, `Agent()` ou automação, pergunte em que contexto foi provado e se é o mesmo em que
vai rodar.** A lista de escopo por chamada de CI é da skill de hardening do domínio de infra, se houver.

## 12. Sinal invariante não separa hipótese, e teste recém-criado nasce curado

**Sinal invariante:** medir um campo que vale o mesmo nos dois grupos e ler como refutação (ex.:
armadilha 10). Disfarce favorito: **campo que diz que o sistema *calcula* algo como possível nunca
diz que aquilo está materializado e atual.** Antes de eliminar hipótese por um sinal, pergunte se o
sinal seria diferente caso ela fosse verdadeira.

**Teste que nasce curado:** reproduzir em artefato novo (agente descartável, branch, pasta, PR) herda
o estado corrente, que **já traz a correção** — a conclusão vira "não há defeito", e o defeito segue
no artefato velho. **Reproduza no artefato que falhou, ou num de mesma idade.**

⚠️ Os dois se reforçam: o sinal invariante elimina a hipótese certa, e o teste curado confirma.

## 13. A allowlist do agente fixado na pasta é teto de TODO subagente abaixo dele

`Agent(…)` do agente da raiz recorta o registro inteiro da sessão. Subagente despachado herda o teto
e faz interseção com a própria lista — nome que o chefe não declarou **não existe** para ninguém
abaixo. Sintoma indistinguível de não instalado: `Agent type '<pacote>:<nome>' not found` com a
lista de disponíveis. **A lista é a prova:** igual, item a item, ao `Agent()` do agente fixado, é
teto herdado. Consequência: todo chefe despachado como subagente sob outro chefe com lista perde os
próprios subalternos. Teste que separa: o mesmo da armadilha 10.

⚠️ **Ao auditar `Agent()` com lista, a pergunta não é só "ele precisa acionar este nome?", é
"alguém que ele despacha precisa?"**

**Desenho adotado:** chefe com `Agent` **sem lista** (derruba o teto); apoio com lista curta. Medido:
`Agent` sem lista alcança tudo, inclusive quem mantém as definições; `permissions.deny` nominal
barra só o nome declarado, com texto próprio (`denied by permission rule`). No evento de hook, a tool
chama-se **`Agent`**, o alvo vem em **`tool_input.subagent_type`** qualificado, e **`agent_type`**
diz quem despacha. A trava "ninguém aciona `stan-lee`" mora num **hook de guarda de
despacho do pacote de núcleo**, que vale em qualquer pasta — **trava que mora em arquivo de pasta
não é trava do ecossistema**, vale só onde alguém lembrou de copiá-la.

**Ressalvas medidas:**
- A lista do apoio **não** barrou tipo embutido: sob chefe sem lista, apoio com lista despachou
  `general-purpose`, que chegou com as tools dele (inclusive `Bash`). Não conte com a lista para
  conter `general-purpose` ou `Explore`; a conduta mora na `protocolo-agentes`.
- Em subagente, a lista não encolhe a listagem de tipos que ele lê. **Para custo de contexto em
  subagente, o corte é tirar `Agent`, não encurtar a lista.** Para medir: no `.jsonl` do subagente,
  conte `addedTypes` de um único anexo `agent_listing_delta` com `isInitial: true`.

## 14. `tools:` escolhe a tool, nunca o argumento dela

`tools:` diz **quais** tools, não **onde** nem **sobre o quê**. `Write` escreve em qualquer caminho;
conector de Drive alcança o Drive inteiro; `execute_sql` roda qualquer SQL que a credencial permita.
Frase no corpo ("escreve só nessa pasta") é instrução, não controle.

Restringir por argumento tem um caminho dentro do pacote: **hook `PreToolUse`** declarado no
manifesto, que lê a entrada e devolve `permissionDecision` `ask` ou `deny`. Vale em toda sessão com o
pacote instalado. Hook sobre tool de MCP: conferir o nome exato no roster antes (armadilhas 4 e 5).

⚠️ `ask` protege a **ação**, nunca o **conteúdo**: depois do clique, o resultado inteiro entra no
contexto. Dado que não pode entrar (pessoal linha a linha, financeiro) se protege na origem —
credencial só de leitura, barreira por coluna —, nunca por `ask` nem por instrução.

## 15. Resolução de conflito e renumeração mudam o que estava fora do seu campo de visão

**`git checkout --ours` / `--theirs` resolve o ARQUIVO inteiro, nunca a linha.** O que o outro ramo
mudou **fora** do bloco de conflito vai junto, calado. ⚠️ **O teste certo é
`git diff <base>..<outro-ramo> -- <arquivo>`**, nunca só o bloco entre `<<<<<<<` e `>>>>>>>`. O
defeito tem esta cara: parágrafos novos no corpo de agentes somem porque a única diferença *na linha
em conflito* era um nome a mais; suíte e conferência ficam verdes.

**Renumerar uma lista quebra quem cita pelo número.** A citação continua apontando para a posição
antiga, agora com outro conteúdo — sem erro, só manda o leitor ao lugar errado. **Número de item é
identificador, não posição.** Antes de alterar qualquer numeração, `grep -rn "rmadilha[s]* [0-9]"`
na raiz e tratar cada acerto; o mesmo vale para número de decisão e de seção citados.

## 16. Chefe de domínio tem `Agent` sem lista, e não declara colega nenhum

Chefe se reconhece por `Agent` **sem parênteses** no `tools:` — alcança qualquer agente instalado e
**não declara** `Agent(colega)`. Auditoria que aponta "falta `Agent(fulano)` no chefe" é **falso
positivo**.

⚠️ **Duas exceções ao "alcança", e nenhuma vira `Agent(...)` no arquivo:** o hook de guarda de
despacho **nega** acionar `stan-lee`, venha de quem vier; e, pela `protocolo-agentes`, o
chefe não aciona apoio de outro domínio direto (regra de comportamento, não trava). Quem declara nome
é **apoio**, com lista fechada e nome qualificado (armadilha 10).

## 17. O `skills:` não chega ao agente fixado na sessão

O `skills:` é pré-carregado só quando o agente é despachado por `Agent()`. Fixado pelo `"agent"` do
`settings.json`, ele abre com o corpo e sem nenhuma skill do frontmatter. Sintoma: regra da skill
que o agente "esquece" só quando abre a sessão. Cobre-se com hook de início de sessão que **lista**
as skills; injetar o conteúdo por hook não serve, porque contexto adicional grande chega cortado.
Antes de concluir que um agente fixado "tem" uma skill, procurar no transcript a chamada da tool
`Skill` ou o `Read` do `SKILL.md`.
