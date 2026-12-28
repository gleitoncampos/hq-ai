# Decisões de desenho por trás do roteamento

O `SKILL.md` carrega as consequências operacionais. Aqui fica o *por quê*, para quando alguém quiser
mudar o desenho e precisar saber o que a regra protegia.

## Medição e publicação — por que o caminho é indireto

**`modok`** tem `Bash` e só alcança o `howard-the-duck`, porque medir consumo exige `Bash`,
e agentes de gestão/registro não devem ter essa tool (menor privilégio). Consequência: **quem o aciona
passa no prompt o identificador da sessão, o local dos registros dela (a pasta dos transcripts) e o
nome do registro de custo** (`protocolo-agentes`, `references/os-dois-reportes.md`). Ele não descobre
sozinho, por design — varrer transcrições seria ler sessões de outros projetos sem necessidade.

**`betty-brant`**: só leitura e a tool de publicação, sem `Write`/`Edit`/`Bash` — não dá a
tool de publicar a quem também escreve e commita código, o que misturaria "produzir" e "publicar" na
mesma superfície de risco. Consequência: **quem o aciona passa o caminho exato do arquivo e, se for
atualização, a URL já publicada.** Sem isso, cada acionamento vira um link novo: ele não tem memória
entre chamadas nem varre pasta para adivinhar a publicação anterior.

## `stan-lee` — por que a exceção de governança existe, e por que é estreita

A proibição de editar arquivo de agente e de skill impede **deriva silenciosa**: a definição do
sistema mudando sem que uma pessoa tenha decidido, e sem registro de por quê. Vale para todos os
outros sem folga.

Ele é a exceção porque sua matéria de trabalho **é** essa definição — sem `Write`/`Edit` não
concluiria a tarefa, e agente instruído a fazer o que não consegue improvisa. Três travas, cada uma
protegendo uma coisa:

1. **Proposta completa antes de gravar, com aval humano explícito.** Quem decide continua sendo uma
   pessoa.
2. **O aval tem de ser do humano responsável**, definido num lugar só. Se aval de colega valesse,
   qualquer agente contornaria a proibição pedindo a ele.
3. **Skill de terceiro continua intocável.** Editar fork o torna não-diffável contra o upstream; a
   correção mora nos arquivos próprios.

O `Bash` dele se restringe ao escopo concreto (empacotar skill, commitar a alteração de definição).

## Granularidade de delegação ≠ granularidade de PR

Uma chamada por tela/componente (`scarlet-witch`) ou por módulo/endpoint (`mister-fantastic`) é
granularidade de **chamada**. Nem sempre 1 tela = 1 PR; quanto agrupar num PR é decisão separada.

## `Bash` na infra, agente por agente

- **`ant-man`** é o único que muda ambiente, e só em `localhost`: docker, compose, npm,
  dev-server. Nunca `login` nem `push`.
- **`war-machine`** roda `plan`/`validate` e muda o state só por `import`, com confirmação; nunca
  `apply`.
- `iron-man`, `shuri`, `ultron`, `watcher`, `black-widow` e
  `bishop` têm `Bash` **só de leitura**.
- **`colossus`** não tem `Bash` por desenho: varre arquivo local com busca.

## O que uma guarda em hook costuma negar

Para qualquer agente, antes de executar: `git push`/`merge`/`rebase`, `--no-verify`,
`reset --hard`, `clean -f`, escrita no GitHub pelo `gh`, leitura de valor de segredo e — onde o
domínio de infra estiver instalado — mutação de Terraform (o `import` pede confirmação), verbo de
escrita da nuvem, `kubectl apply`, docker apontado para host remoto e `ansible-playbook` sem
`--check`. A guarda **não** barra servidor local, instalação de dependência nem suíte de teste: para
os não técnicos com `Bash`, o que segura isso é o texto do próprio agente.
