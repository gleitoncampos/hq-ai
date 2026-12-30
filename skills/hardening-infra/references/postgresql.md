# PostgreSQL

Documentação lida em 2026-12-29: **PostgreSQL 18 (18.7)**. Para outra versão, trocar o número no endereço.

Base do valor: **F** = o fabricante recomenda no texto; **P** = é o padrão do fabricante, e o achado é ter
saído dele; **O** = opção documentada, e o valor é critério desta skill: a proposta diz isso.

| # | Opção | Valor recomendado | Base | Motivo | Risco de aplicar | Fonte |
|---|---|---|---|---|---|---|
| 1 | `listen_addresses` | `localhost` e o endereço interno necessário; sem `*` ou `0.0.0.0` | P | Menos interface recebendo tentativa de conexão | Cliente que usa outro endereço perde a conexão; exige reiniciar | C |
| 2 | `ssl` | `on` | O | O padrão é `off`: senha e dado passam sem cifra | Sem certificado e chave válidos o servidor não sobe | C, T |
| 3 | `ssl_min_protocol_version` | `TLSv1.2` ou `TLSv1.3` | P | Tira TLS 1.0 e 1.1 | Cliente antigo não conecta | C |
| 4 | `password_encryption` | `scram-sha-256` | F | Hash MD5 é fraco, e o suporte vai acabar | Vale só para senha nova: cada usuário precisa trocar a sua; driver antigo pode não aceitar | A, C |
| 5 | `pg_hba.conf`: método | `scram-sha-256` no lugar de `md5` e `password` | F | `password` passa a senha em claro | Usuário com senha ainda em MD5 não entra: trocar as senhas antes | A, H |
| 6 | `pg_hba.conf`: `trust` | nenhuma linha em rede; em `local`, só se a máquina é dedicada | O | `trust` entra como qualquer usuário, sem senha | Script local sem senha para | H |
| 7 | `pg_hba.conf`: tipo da linha | `hostssl` no lugar de `host` para acesso remoto | O | `host` aceita conexão sem TLS | Cliente sem TLS para; exige `ssl = on` | H |
| 8 | `pg_hba.conf`: banco, usuário e endereço | nomeados, sem `all` com `0.0.0.0/0` ou `::/0` | O | Cada linha abre só o necessário | A primeira linha que casa decide: ordem errada bloqueia ou libera demais | H |
| 9 | `pg_hba.conf`: `clientcert` | `verify-full` nas linhas `hostssl` de administração | O | Exige certificado do cliente no nome do usuário | Quem não tem certificado fica de fora; exige `ssl_ca_file` | H, T |
| 10 | `log_connections` | `receipt,authentication,authorization` | O | O padrão não registra conexão | Mais volume com muita conexão curta; antes da 18 o valor é `on` | L |
| 11 | `log_disconnections` | `on` | O | Mostra o fim e a duração da sessão | Mais volume de log | L |
| 12 | `log_line_prefix` | com hora, processo, usuário, banco e origem: `%m [%p] %q%u@%d %h ` | O | O padrão só traz hora e processo | Leitor de log que espera o formato antigo quebra | L |
| 13 | `log_statement` | `ddl` | O | Registra mudança de estrutura; o padrão é `none` | Comando com senha escrita (`ALTER ROLE ... PASSWORD`) vai para o log: usar `\password` no `psql` | L |
| 14 | `log_file_mode` | `0600`, ou `0640` com a pasta fora dos dados | F | Log pode ter dado sensível | Coletor que lê por outro usuário perde o acesso | L |
| 15 | `idle_in_transaction_session_timeout` | diferente de `0`, com o tempo que a aplicação suporta | O | Transação esquecida segura bloqueio e conexão | Trabalho longo que para no meio da transação é encerrado | S |

## Fontes

- **C**: https://www.postgresql.org/docs/18/runtime-config-connection.html
- **L**: https://www.postgresql.org/docs/18/runtime-config-logging.html
- **S**: https://www.postgresql.org/docs/18/runtime-config-client.html
- **H**: https://www.postgresql.org/docs/18/auth-pg-hba-conf.html
- **A**: https://www.postgresql.org/docs/18/auth-password.html
- **T**: https://www.postgresql.org/docs/18/ssl-tcp.html

Papel de superusuário, permissão em esquema e extensão ficam no banco, não nos arquivos: são lacuna.
