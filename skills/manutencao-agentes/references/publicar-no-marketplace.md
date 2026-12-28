# Publicar no marketplace: a versão sobe, e o número sai da conferência

**O número de versão é o único sinal que distingue conteúdo novo de velho.** Versão igual é
atualização **pulada, em silêncio**. Conteúdo que entra na branch principal sem número novo não
alcança ninguém — e parece publicado.

⚠️ **O ritmo em que alcança varia por cliente, e quem publica não controla nenhum.** Num cliente a
instalação pode acompanhar sozinha; noutro, só quando a pessoa roda o comando de atualização.
**Não escreva nem prometa "ainda não chegou a ninguém".** Publicar é o ponto sem volta — a
conferência é antes.

## Quem escreve o número não é quem abre o PR

Se quem abre o PR escrevesse o número, dois PRs abertos ao mesmo tempo conflitariam sempre nos
arquivos de versão — e dois PRs da mesma base reivindicariam o mesmo número, o segundo errado sem
sinal nenhum (o primeiro a entrar fica certo; o segundo entra sem subir a versão e ninguém recebe).
Por isso **o número é escrito uma vez, depois do merge, por um escritor automático, numa linha do
tempo só.** O conflito deixa de existir.

**O que cabe ao PR são três coisas — nenhuma é o número:**

1. **Não tocar em arquivo de versão** (manifesto do pacote nem do marketplace). A conferência
   automática recusa o PR que escreva ali.
2. **Trazer o rótulo do grau** — `patch`, `minor` ou `major`. Sem rótulo, a conferência reprova o
   PR que tocou um pacote.
3. **Escrever o bloco do changelog sob o cabeçalho de não publicado, com título sem número.** O
   número entra depois, quando o escritor automático move o bloco.

**Mudança que não viaja no pacote não pede rótulo** — teste, script e documentação de repositório.
**Um PR pode tocar mais de um pacote:** cada um tem versão própria e um bloco de changelog próprio.

## Como abrir o PR: o corpo já chega com o template dentro

**O corpo registra** o que foi medido, com comando e saída, e o **aval humano, nominal, com o autor
identificado**. Veredito de agente não entra — nem no texto, nem como evidência de item do checklist.

**Monte o corpo como arquivo que contém o template inteiro** — seções e checklist, com marcado só o
que você de fato mediu — e entregue à pessoa **um comando** para ela abrir:

```bash
gh pr create --title "<titulo>" --label "<bump:patch|minor|major>" --body-file "<caminho do corpo>"
```

Item que não se aplica: **marque e escreva `n/a` com o motivo**, em vez de apagar.

⚠️ **`gh pr create` sem `--body` entra em modo interativo** e pergunta qual template usar — é o
comando esperando uma pessoa, não o template sendo aplicado. O defeito a evitar é o corpo não conter
o template: com ele dentro do arquivo, `--body-file` resolve em uma passada, sem um segundo
`gh pr edit`.

## O que esta página não cobre

- **Quando abrir PR, e se a mudança deve existir** — decisão humana, antes daqui.
- **`push`, `merge` e `deploy`** seguem exigindo aval humano explícito na hora da ação, e o merge,
  revisão aprovada de outra pessoa — Regra Zero, na `protocolo-agentes`. A revisão só existe depois
  do push. Esta página é sobre o número, não sobre a permissão.
