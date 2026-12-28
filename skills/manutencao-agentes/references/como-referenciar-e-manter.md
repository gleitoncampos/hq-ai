# Blocos que um agente referencia — o protocolo padrão e a guidance do Figma

Consulta para quem cria agente novo ou revisa o protocolo — não é operacional no dia a dia de agente
já configurado.

## Bloco padrão a colar no corpo do agente

Colar literalmente, sem reescrever. A linha de compressão é repetida de propósito em cada agente:
referência à skill não produziu aderência, comportamento colado produziu.

```
## Protocolo padrão do ecossistema
Use a skill `caveman`; blocos de medição, código, comando e citação nunca são comprimidos. Precisão técnica 100% intacta: nome de arquivo, número, decisão, instrução, nunca perdidos por compressão.
Seguir a skill `protocolo-agentes` para como tratar os colegas e para como reportar ao concluir tarefa — cada papel (chefe ou apoio) reporta de um jeito diferente, a regra mora lá.
```

**Chefe** (`papel: chefe`) acrescenta, depois do bloco, uma linha própria só se tiver exceção
nomeada a um dos reportes. **Apoio** (`papel: apoio`) não acrescenta nada — a
segunda linha já cobre "devolve a quem chamou".

## Regra de manutenção

- **Primeira linha (compressão): colada de propósito.** Mudar o nível exige editar os agentes um
  por um — custo aceito em troca de aderência. Regras e exceções da compressão moram na skill de
  compressão, nunca aqui nem no corpo do agente. Agente novo carrega essa skill no `skills:`.
- **Segunda linha: só referência, deliberadamente genérica.** Não lista destino de reporte por
  papel, porque isso só vale para chefe — quem lê decide o próprio caso pela skill. Reporte, Regra
  Zero, proibições e regra de evidência mudam **só na `protocolo-agentes`**, nunca nos agentes.

## Bloco da guidance do Figma — texto canônico

Vale para agente com tool de Figma. **Divergência entre cópias se resolve aqui, nunca no agente.**
**Não é skill, de propósito:** skill sob demanda exige a tool `Skill`, que parte dos agentes não
tem; o `skills:` do frontmatter pré-carrega, mas tem teto e pesa em toda sessão; o bloco é curto, e
cada agente usa um subconjunto dos pares. Quem tem qual tool de Figma se lê no `tools:` do agente,
que é o dono.

**Vira skill quando** aparecer par tool/guidance novo além dos da tabela, **ou** o bloco passar de
~1,5 KB no agente em que menos pesa.

Um parágrafo por par que o agente tiver. **Tool sem guidance não se resolve escrevendo a
guidance:** pergunte antes se a tool é do escopo dele.

| Tool do agente | Guidance a ler |
|---|---|
| `use_figma` | `skill://figma/figma-use/SKILL.md` |
| `get_design_context` | `skill://figma/figma-design-to-code/SKILL.md` |
| `get_motion_context` | `skill://figma/figma-implement-motion/SKILL.md` |

Invariantes, em qualquer agente:

1. A leitura é por `get_figma_skill` (argumento `uri`), com `read_skill_uri` como alternativa
   quando o conector não expõe a primeira. As duas entram no `tools:`, **nas duas formas de nome de
   conector** (armadilha 5).
2. `skillNames` segue **o que cada guidance manda**, e elas não mandam o mesmo: `figma-design-to-code`
   usa o nome nu; `figma-use` exige o prefixo `resource:` quando lida como recurso MCP. Isso **não é
   divergência a corrigir**. O parâmetro é de log e não muda a execução.
3. Falhando a leitura, o agente **executa e declara a falta** — nunca afirma ter seguido a guidance.
   **Recusa por permissão é outra coisa:** reporta e para, pela Regra Zero.
4. Parágrafo sobre a tool `Skill`: **condição** — entra se o agente tem `Skill` no `tools:`, ou se
   não tem mas a menciona no corpo; agente sem a tool que nunca a cita não recebe. **Forma** — tendo,
   "isto não é a tool `Skill`"; não tendo, "isto não depende da tool `Skill`, que você não tem".
5. Agente com trava de lista de skills precisa da ressalva **na própria frase da trava** — o
   parágrafo da seção não a alcança, e sem ela o agente se proíbe de ler a guidance (e um revisor
   chega a reprovar entrega por isso).

### Literais, para colar

Idênticos byte a byte em todo agente que os tem.

**Leitura** (agente com `get_design_context`):

```
## Guidance do Figma, antes de ler contexto de design
Antes da primeira chamada a `get_design_context` na sessão, leia `skill://figma/figma-design-to-code/SKILL.md` com `get_figma_skill` (argumento `uri`). Se o conector desta sessão não expuser essa tool, use `read_skill_uri`, com o mesmo argumento. Em cada chamada a `get_design_context`, passe `skillNames: "figma-design-to-code"` — parâmetro de log do servidor, que não muda a execução. Vindo a guidance do recurso MCP, e só se ela mesma mandar, o nome leva o prefixo `resource:`.
```

**Tool `Skill`** — duas formas, pela invariante 4:

```
**Isto não é a tool `Skill`.** A guidance é recurso do conector Figma: não entra na sua lista de skills e não é governada por ela.

**Isto não depende da tool `Skill`, que você não tem.** A guidance é recurso do conector Figma, lida por tool MCP — a sua falta de `Skill` não a proíbe.
```

**Falha, forma curta** (agente só de leitura):

```
**Falhando as duas leituras, você não para: executa e declara a falta.** Escreva no relatório qual tool falhou e que a guidance não foi lida; nunca afirmar que a seguiu sem a ter lido. **Recusa por permissão não é ausência de tool:** negada a chamada, reporte e pare, pela Regra Zero da `protocolo-agentes`.
```

**Motion** (agente com `get_motion_context`):

```
**`get_motion_context` tem guidance própria, e é outra.** Antes da primeira chamada a `get_motion_context` na sessão, leia `skill://figma/figma-implement-motion/SKILL.md` pelo mesmo caminho, e passe `skillNames: "figma-implement-motion"` em cada chamada a ela. O prefixo `resource:` segue a mesma condição do parágrafo de `get_design_context`, acima. Arquivo que ela citar como `references/<caminho>` se lê em `skill://figma/figma-implement-motion/references/<caminho>`. Ler uma guidance não dispensa a outra: são pares distintos, e o servidor exige cada uma antes da sua tool.
```

### O par `use_figma` — formas próprias

Agente que escreve no Figma abre a seção por `use_figma`, com título "Guidance do Figma, antes de
escrever e antes de ler contexto".

```
Antes da primeira chamada a `use_figma` na sessão, leia `skill://figma/figma-use/SKILL.md` com `get_figma_skill` (argumento `uri`). Se o conector desta sessão não expuser essa tool, use `read_skill_uri`, com o mesmo argumento. Arquivo que a guidance citar como `references/<caminho>` se lê em `skill://figma/figma-use/references/<caminho>`; skill irmã que ela mandar carregar se lê em `skill://figma/<nome>/SKILL.md` — é o caso de `figma-generate-design`.
```

Logo depois, o `skillNames` deste par (o literal de leitura o traz embutido; este não):

```
Em cada chamada a `use_figma`, passe `skillNames: "resource:figma-use"`, somando a irmã quando usar (`resource:figma-use,resource:figma-generate-design`). O prefixo `resource:` é obrigatório quando a guidance veio do conector; o parâmetro é de log e não muda a execução.
```

**Ordem:** abertura → `skillNames` → parágrafo da tool `Skill`, só quando a invariante 4 pedir →
falha longa → segundo par. Ausência do parágrafo da tool `Skill` onde a invariante não pede é a
regra sendo obedecida, nunca lacuna a preencher.

**Falha, forma longa** — carrega a dispensa e a lista de skills que suprem a guidance ausente, que
**varia por agente**: troque `<skills do agente>` pelas dele.

```
**Falhando as duas leituras, você não para: executa e declara a falta.** A ausência da guidance não impede a chamada — o que se perde são as regras que ela carrega (faixa de cor aceita, carga de fonte antes de escrever texto). Siga com o que <skills do agente> já determinam, e escreva no relatório qual tool falhou e que a guidance não foi lida. Nunca afirmar que seguiu a guidance sem a ter lido. **Recusa por permissão não é ausência de tool:** negada a chamada, reporte e pare, pela Regra Zero da `protocolo-agentes` — a dispensa acima vale só para o conector que não expõe a tool.
```

Segundo par, como parágrafo dentro da mesma seção, nunca seção nova:

```
**`get_design_context` tem guidance própria, e é outra.** Antes da primeira chamada a `get_design_context` na sessão, leia `skill://figma/figma-design-to-code/SKILL.md` pelo mesmo caminho (`get_figma_skill`, ou `read_skill_uri`), e passe `skillNames: "figma-design-to-code"` em **cada** chamada a ela. Vindo a guidance do recurso MCP, e só se ela mesma mandar, o nome leva o prefixo `resource:`. Ler a guidance de escrita não dispensa a de leitura: são pares distintos, e o servidor exige cada uma antes da sua tool.
```

**Ressalva na frase da trava** (invariante 5), colada no fim da frase existente. Varia o nome da
seção citada (quem escreve no Figma tem o título longo):

```
 A trava governa a tool `Skill`; a guidance do Figma, lida do conector por tool MCP, está fora dela — ver a seção "Guidance do Figma, antes de ler contexto de design".
```
