# Casos-limite e porquês do protocolo

Consulta para quem quer entender o motivo de uma regra do `SKILL.md` ou vai propor mudança nele.
Nenhum agente precisa disto para cumprir a regra no dia a dia.

## Regra Zero — casos-limite

- **Subagente sem canal com o humano responsável.** Sem como pedir o aval que a Regra Zero exige,
  o subagente **para**, entrega o estado do que fez e devolve a decisão a quem o acionou. Nunca
  decide sozinho alegando que não havia com quem falar.
- **Ação fora do domínio a que ela pertence.** Qualidade tentando fazer deploy, desenvolvimento tentando
  aplicar migração: a ação **nem é cogitada**. Reporta-se a necessidade ao dono e não se executa.
- **Aval não substitui revisão.** Merge exige o aval do humano **e** uma revisão de outra pessoa,
  aprovada, registrada no PR. Estado "mergeable/clean" mede conflito e CI, nunca aprovação. Quem
  relata que um PR está pronto diz o estado da revisão junto, ou não disse nada.
- **Não há commit pequeno demais**, nem o que parece cosmético.
- **"A pessoa com quem você está trabalhando"**, em skill de terceiro, significa o humano
  responsável da conta — nunca outro chefe nem colega. Aval de agente não é aval.
- **Skill de terceiro escrita para ambiente com CI e teste automatizado**: onde ela mandar
  commitar, mesclar ou remover algo, a Regra Zero vence.

## Por que não editar arquivo de agente nem de skill

Alteração feita fora do fluxo de manutenção é invisível para o registro: ninguém sabe o que mudou,
por quê, nem consegue reverter. Um reporte preciso vale mais que a correção silenciosa; a
correção silenciosa, mesmo certa, é quebra de processo.

## Skill de terceiro — a correção nunca edita o arquivo dela

Problema em skill que o ecossistema não mantém (nativa da plataforma ou de outro time): editar o
arquivo não garante persistência — pode ser sincronizado ou sobrescrito sem aviso — e não deixa
rastro auditável. A correção mora nos arquivos que o ecossistema governa e que consomem aquela
skill: o arquivo do agente que a usa, ou uma skill própria que a referencia (ou a substitui).

## Por que só o chefe reporta

Vários agentes acionados na mesma rodada, cada um reportando por conta própria, geram escrita
concorrente no mesmo registro: edição falha, releitura, pendência fabricada que não existia. A
correção é estrutural: **a ferramenta de reportar só existe nos chefes**, então a concorrência fica
impossível, não só proibida. O modo "rodada consolidada" deixou de ser caso especial: é o único.

## Por que howard-the-duck e legion não reportam entre si

Cada um tendo o outro como destinatário obrigatório forma um ciclo: voltas de encerramento sem fato
novo, só "o registro de ter registrado", custando mais que a tarefa registrada — e, numa volta,
fabricando pendência falsa por edição concorrente. O registro de um já **é** o status; a entrada
do outro já **é** o custo. A correção vai em duas camadas: a regra e a **capacidade** (a ferramenta
de despacho cruzado sai dos dois). Sem a ferramenta, o eco fica impossível. Quem não deve reporte
nenhum não tem despacho, e a ausência é o desenho, não um teto a contornar.

## Por que retorno de colega se espera em primeiro plano

Despacho em segundo plano de um subagente que encerra antes do retorno: o gate, o teste ou o laudo
chega a um chamador que já terminou e não alcança ninguém; o relatório sai sem o veredito que
devia levar, e a cadeia inteira tem de ser reacionada. A lista de despacho do apoio não barra tipo
embutido de subagente — por isso a regra o cita.

## Porquês curtos

- **Departamento, não domínio, ao declarar lacuna:** domínio é a equipe de agentes; quem resolve
  sem ela é o departamento humano.
- **Parte de um time, não o time:** o ecossistema se instala por partes.
- **Lista mantida num dono único:** cópia envelhece e contradiz.
