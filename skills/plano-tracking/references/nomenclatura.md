# Nomenclatura de evento e propriedade

Detalhe da régua resumida no corpo da skill. Consulte quando bater dúvida em caso concreto.

## As quatro regras travadas

1. **Um padrão de escrita só**, no produto inteiro. Se já existe um em uso, ele vence.
2. **Verbo no passado, sempre.** O evento registra o que aconteceu.
3. **Um idioma só**, sem mistura — nem no nome do evento, nem no da propriedade, nem nos
   valores de enum.
4. **Valor nunca no nome.** Vira propriedade.

## Casos que mais geram dúvida

### Ação do usuário × consequência do sistema

São eventos diferentes e ambos costumam ser necessários:

| Ruim | Bom | Por quê |
|---|---|---|
| `submit_form` | `form_submitted` + `form_validated` / `form_rejected` | O envio e o resultado são fatos distintos; juntar esconde a taxa de rejeição |
| `click_button` | `<o que o botão faz>_requested` | O nome pelo widget morre quando o botão vira link |

Nomear pelo **fato de negócio**, não pelo widget que o originou. Widget muda em redesign; o
fato, não.

### Um evento com propriedade × vários eventos

| Ruim | Bom |
|---|---|
| `call_started_mobile`, `call_started_desktop` | `call_started` + `device` |
| `error_timeout`, `error_denied`, `error_offline` | `<etapa>_failed` + `failure_reason` |
| `step_1_completed`, `step_2_completed` | `step_completed` + `step_name` |

Regra prática: se dois nomes só diferem por um pedaço, esse pedaço é propriedade.

### Nome de propriedade

- Descreve **o que é**, não de onde veio: `wait_seconds`, não `stateWaitSeconds`.
- Unidade no nome quando houver: `wait_seconds`, `file_size_kb`. Número sem unidade vira
  discussão seis meses depois.
- Booleano com nome afirmativo: `has_guest`, não `no_guest`. Negação dupla em filtro é
  fonte de erro de leitura.
- Enum com valores fechados e listados no plano. String livre não agrega e enche o painel
  de variação de digitação.

### O que nunca entra em nome nenhum

Documento, e-mail, telefone, nome de pessoa, endereço, ou qualquer identificador pessoal —
nem no nome do evento, nem no nome da propriedade, nem como valor de identificador, nem na
querystring da página que dispara o evento.

## Deprecação

Evento vivo não se renomeia. Quando o nome estiver errado ou o significado mudar:

1. Cria o evento novo, com o nome certo.
2. Marca o antigo como `deprecated` no plano, com a data e o substituto.
3. Mantém os dois disparando durante a janela de transição, para a série temporal ter
   sobreposição e alguém conseguir comparar antes e depois.
4. Remove o antigo só depois de a janela fechar — e registra a remoção no plano.
