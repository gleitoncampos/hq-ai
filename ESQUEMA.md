# Esquema neutro de agente

Cada agente é um arquivo `agentes/<dominio>/<nome>.md` com frontmatter e corpo em Markdown. O frontmatter aceita só escalar de uma linha e lista em bloco (`  - item`) ou vazia (`[]`). Valide com `python3 scripts/esquema.py agentes/`.

```yaml
---
nome: heroi-exemplo            # igual ao nome do arquivo
dominio: qualidade               # igual à pasta
papel: apoio                     # chefe | apoio
descricao: "O que faz. Use quando… NÃO use para… (heroi-x)."
skills:                          # cada uma em skills/<s>/SKILL.md ou em dependencias.json
  - nome-da-skill
skills_sob_demanda:              # opcional; cada uma em skills/<s>/SKILL.md ou em dependencias.json
  - outra-skill
capacidades:                     # o que o agente pode fazer
  - leitura
despacha: []                     # nomes de agentes (ou general-purpose)
nivel: medio                     # rapido | medio | forte
---
Corpo: papel, fronteira, procedimento, formato de entrega.
```

| capacidade | significa |
|---|---|
| `leitura` | ler e buscar arquivos |
| `escrita` | criar e editar arquivos |
| `shell` | rodar comandos |
| `despacho` | acionar os agentes de `despacha` |
| `rede` | buscar e ler páginas web |
| `conector:<tipo>` | conector opcional: calendario, email, design, tracker, observabilidade, navegador, nuvem, analytics (produto/marketing), publicacao (artefato compartilhável), documentos (wiki/drive) |

Regras:
- `descricao` contém `NÃO use`.
- Despachar exige a capacidade `despacho`.
- Agente com `conector:*` traz no corpo a cláusula `Conector ausente`. Sem o conector, ele declara a lacuna e nunca simula o resultado.
- O corpo cita outros agentes só pelo `nome`.
- `skills_sob_demanda` (opcional) lista as skills que o agente carrega só quando precisa; no Claude Code não há preload.
- Uma skill vem de `skills/<s>/SKILL.md` (própria do repo) ou de `dependencias.json` (de terceiro).
- Toda skill citada no corpo entre crases (de qualquer das duas fontes) está em `skills` ou em `skills_sob_demanda`, nunca nas duas.
- Agente que declara skill de terceiro em `skills` ou `skills_sob_demanda` traz no corpo a cláusula `Skill ausente`.
