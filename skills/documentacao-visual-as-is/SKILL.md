---
name: documentacao-visual-as-is
description: Use quando pedirem "documentar o sistema atual", "levantar o AS-IS", "printar todos os estados antes de redesenhar" ou qualquer auditoria visual do comportamento atual com acesso ao código-fonte local e capacidade de rodar o sistema. NÃO use para screenshot de sistema de terceiro sem código-fonte nem controle de estado, para organizar screenshots já capturados (isso é `organizacao-pre-design`) nem para decidir o que redesenhar a partir do material.
---

# Documentação Visual AS-IS

Gerar screenshots reais que documentam fielmente como um sistema se comporta hoje, de um jeito que
**qualquer pessoa consiga repetir a captura só lendo a documentação gerada**.

Pressupõe **acesso ao código-fonte local** e capacidade de rodar o sistema numa máquina controlada.
Quando se aplica: alguém vai redesenhar e precisa de referência fiel; não há documentação visual
atualizada e o manual não escala; ou é preciso material de auditoria que sobreviva a quem lembra do
sistema.

## Princípios inegociáveis

Não se flexibilizam por prazo — a documentação AS-IS só vale se for fiel.

1. **Nunca alterar o sistema para "consertar" nada durante a captura.** Documentar é auditoria
   passiva: bug, inconsistência ou valor técnico vazando na UI entram no relatório, não viram
   correção no código.
2. **Nunca fabricar estado que não existe ou não é alcançável.** Código morto, dependência de
   hardware, dado de produção sem equivalente local: documentar **por que** não foi capturado —
   nunca simular a aparência dele.
3. **Zero alteração permanente no repositório documentado.** Ele costuma ser de outro time: mock,
   variável temporária e script de captura moram **fora** do repositório, em pasta temporária, ou
   são revertidos ao final.
4. **Reprodutibilidade importa mais que velocidade.** Se ninguém repete a captura lendo só a
   documentação gerada, falta registrar o "como".
5. **Nomear pelo que existe, não pelo que deveria existir** — nunca a versão mentalmente corrigida
   de quem captura.

## Passo a passo

1. **Inventário de estados antes de capturar** — sem lista prévia a captura vira exploração sem
   critério de parada. Fonte (ao menos uma): mapeamento arquitetural, especificação de
   produto/requisitos, ou varredura do código — nesse caso declarar que o inventário é
   **auto-derivado**. Citar a fonte no material final; se o inventário mudar no meio, registrar a
   divergência em vez de ajustar a contagem em silêncio.
2. **Fixar o padrão de captura** — viewport/dispositivo, exceções conhecidas (ex.: estado com
   layout desktop próprio no código), engine (preferir headless/roteirizável). Decidir uma vez e
   aplicar em tudo: viewport inconsistente no mesmo lote inutiliza a comparação depois.
3. **Rodar o sistema localmente.** Dependência que exija credencial privada é **etapa humana**:
   quem captura não manuseia segredo nem token de terceiro.
4. **Mock mínimo pela escada de fidelidade** — começar no degrau mais simples que sustente o estado,
   subir só quando o anterior for visivelmente insuficiente, nunca pular para o mais caro "para
   garantir". Os 4 degraus: `references/escada-fidelidade-mock.md`.
5. **Capturar por automação**, nunca à mão — screenshot programático é repetível, documenta o
   "como" e não esquece estado da lista.
6. **Nomear pelo código do estado:** `<prefixo>_<código>[__detalhe].<ext>` —
   `references/nomenclatura-e-indice.md`.
7. **Índice ao lado das imagens** (ex.: `INDEX.md`), com aviso de proveniência, tabela
   arquivo→código→descrição→observação e **parágrafo de método**. Sem o método, não é reprodutível.
   Formato: `references/nomenclatura-e-indice.md`.

## Achados incidentais, limites e reuso

**Documentar, nunca corrigir.** Distinguir achado que confirma algo já mapeado de achado novo, e
reportar contradição com suposição anterior mesmo quando inconveniente. "Não capturável localmente"
entra no índice **com o motivo específico** — "não deu" não é entrada válida. Casos legítimos:
`references/achados-e-limites.md`.

**Reuso entre módulos:** antes de capturar do zero, verificar se o estado reutiliza componente já
documentado em outro módulo — e **confirmar visualmente** antes de presumir. Nome parecido não
garante componente igual, e AS-IS incorreto é pior que AS-IS inexistente.

## Higiene de ambiente — checklist de saída, sempre

- [ ] Variável temporária removida
- [ ] Processo/servidor de apoio derrubado
- [ ] **Nenhum commit no repositório-alvo**
- [ ] Status do controle de versão confirmado limpo
- [ ] Scripts e mocks fora do repositório, nunca versionados junto com código de produção

## Granularidade de execução

- Uma execução por unidade de escopo coerente (um módulo/fluxo por vez), nunca o sistema inteiro
  de uma vez: facilita a auditoria e não perde trabalho parcial se algo travar.
- Servidor local em porta fixa **colide em execuções paralelas**: rodar em sequência, salvo
  ambiente/cópia de trabalho totalmente isolado (que custa dependência duplicada e credencial
  repetida).
- Dimensionar a expectativa de custo pelo módulo **mais complexo**, não pela média.
