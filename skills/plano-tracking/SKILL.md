---
name: plano-tracking
description: Use ao desenhar o plano de tracking/telemetria de um produto ou jornada — quais eventos existem, como se chamam, o que carregam de propriedade e onde disparam — e ao instrumentar esses eventos no código. Gatilhos - "plano de tracking", "mapear eventos", "instrumentar analytics", "quais eventos essa tela precisa", ou funil já instrumentado com etapa cega. NÃO use para analisar dado já coletado nem montar dashboard, para decidir qual métrica de negócio perseguir, nem para o parecer de privacidade dos campos, que é da `privacidade-dados`.
---

# Plano de tracking

Plano de tracking é um **contrato** entre quem pergunta (produto) e quem responde (dado): existe
antes do código e sobrevive a ele. **Princípio central: todo evento nasce de uma pergunta de negócio
com dono.** Evento sem pergunta é ruído que alguém paga para armazenar e ninguém olha.

## O entregável

Sempre o arquivo **`PLANO-TRACKING.md`**, na raiz da pasta do projeto. Responder só no chat **não é
entrega**: o plano é consultado na implementação, na revisão e meses depois. Colunas fixas — nome ·
etapa da jornada · o que responde · trigger exato · front/back · propriedades · arquivo de origem ·
fase · status. Estrutura obrigatória e exemplo de linha: `references/estrutura-do-plano.md`.
**Campo em branco é dev interpretando sozinho.**

## As sete decisões, em ordem

**Etapa que é processo assíncrono (fila, job, callback, webhook, integração com terceiro): antes da
decisão 1, abra `references/processo-assincrono.md` e mapeie a máquina de estados.** A anatomia
entrada · sucesso · falha · abandono não basta ali: estado depois do qual o processo ainda pode mudar
(timeout que ainda recebe resultado) é evento próprio, nunca propriedade de status, e a máquina de
estados entra no `PLANO-TRACKING.md`.

1. **Inventário por etapa da jornada, não por tela.** Listar as etapas, aplicar a anatomia a cada
   uma, e só então amarrar evento a tela e arquivo. Inventário por tela dá cobertura desigual — a
   transição onde o funil vaza fica sem nenhum evento.
2. **Anatomia da etapa: entrada · sucesso · falha · abandono.** Entrada = quantos chegaram; sucesso =
   quantos seguiram; **falha = quantos o sistema barrou, com o motivo como propriedade**; abandono =
   quantos saíram sem tentar. **Faltar o evento de falha é o erro mais comum e o mais caro:** sem
   ele, "desistiu" e "o sistema não deixou" ficam indistinguíveis — problemas opostos, donos
   opostos. Etapa que não tem os quatro **declara a ausência com o motivo**, nunca deixa em branco.
3. **Nome: um padrão só, travado.** Padrão existente vence; **verbo no passado**
   (`call_started`) — o evento registra o que aconteceu; um idioma só; **proibido valor no nome** —
   `call_started_mobile` é um evento com a propriedade `device`, não dois eventos (valor no nome
   multiplica evento, quebra o funil e impede segmentar). Régua detalhada: `references/nomenclatura.md`.
4. **Evento, propriedade ou property de usuário?** "O que aconteceu" = evento · "de que tipo, onde,
   qual, por quê, quanto" = propriedade · "quem é a pessoa, de forma persistente" = user property ·
   "de que conta/contexto é a sessão" = super property. Na dúvida entre evento novo e propriedade,
   **é propriedade** — quase sempre.
5. **Identidade sem login.** Boa parte da jornada pode acontecer com quem não tem conta. Definir o
   identificador anônimo e quando nasce; o momento do identify/alias e o destino dos eventos
   anteriores a ele; e tratar segunda pessoa na mesma sessão (convidado na mesma jornada) como
   **propriedade da mesma chamada**, nunca identidade sobrescrita — sobrescrever no meio da sessão
   embaralha o funil de forma irreversível. **Nunca usar dado pessoal como identificador**
   (documento, e-mail, telefone, nome) — nem em id, nem em querystring, nem em nome de propriedade.
6. **Front ou back: quem é a fonte canônica.** Backend fica com o que só existe lá (duração real,
   motivo técnico de desconexão, processamento assíncrono, estado que o cliente não enxerga);
   frontend com intenção e interação (clique, entrada em tela, abandono, erro apresentado). Podendo
   disparar dos dois lados, **escolher um e declarar no plano** — dois lados disparando gera
   contagem dupla que ninguém percebe até o número não fechar.
7. **Régua de "quanto é demais".** Todo evento entra com **pergunta de negócio e dono**. Sem os dois,
   corta: não existe evento "por garantia".

## Critério de aceite por evento

Cada linha carrega critério verificável: **dispara exatamente 1 vez, só em X, com a propriedade Y
presente e preenchida, e não dispara em Z.** Sem isso não há como validar a instrumentação — evento
duplicado só aparece quando a métrica está com o dobro do valor, semanas depois.

## Versionamento e compatibilidade

**Nunca renomear evento vivo, nunca mudar o significado de propriedade existente** — o histórico não
se renomeia junto e a série temporal quebra no meio. Mudou o significado: criar evento novo, marcar o
antigo como `deprecated` com a data, manter os dois disparando na janela de transição (passo a passo
em `references/nomenclatura.md`).

Antes de inventar nome, propriedade ou padrão, **consultar o que já existe nos outros produtos ou
aplicações do mesmo ecossistema**. Há convenção? Ela vence. Precisando divergir, **declarar a
divergência no plano, com o motivo** — duas convenções sem registro tornam impossível qualquer
pergunta que atravesse dois produtos.

## Privacidade: classificar aqui, decidir lá

Toda propriedade nasce classificada — `sem dado pessoal` · `dado pessoal` · `dado sensível`. **A
classificação é sua e é obrigatória. O veredito não é seu**: é de quem responde por privacidade
(skill `privacidade-dados`), alcançado pelo caminho que o seu papel permite — apoio devolve o
handoff ao chefe, que encaminha.
Propriedade pessoal ou sensível vira item de handoff explícito, e a **instrumentação dela fica
bloqueada até o parecer voltar**.

## Anti-padrões

Os erros recorrentes, com o mecanismo de cada um: `references/anti-padroes.md`. **Ler antes de
instrumentar** — parte deles só aparece em produção, quando o dado já está contaminado.
