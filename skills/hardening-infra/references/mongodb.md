# MongoDB

Documentação lida em 2026-12-29: **MongoDB 9.0 (a versão `current` do manual na data)**. O endereço `manual` muda de versão com o tempo; para a do ativo, usar `/docs/v8.0/` no lugar de `/docs/manual/`.

Base do valor: **F** = o fabricante recomenda no texto; **P** = é o padrão do fabricante, e o achado é ter
saído dele; **O** = opção documentada, e o valor é critério desta skill: a proposta diz isso.

| # | Opção | Valor recomendado | Base | Motivo | Risco de aplicar | Fonte |
|---|---|---|---|---|---|---|
| 1 | `security.authorization` | `enabled` | F | No padrão, `disabled`, qualquer usuário faz qualquer ação | Cliente sem usuário e papel certos para; criar o administrador antes | S, C |
| 2 | `security.keyFile` ou `security.clusterAuthMode` | `x509`, ou `keyFile` definido | F | Membro do cluster precisa se autenticar; `x509` é o recomendado | Membro sem a mesma chave ou certificado sai do cluster; mudar em etapas | S, C |
| 3 | `security.transitionToAuth` | `false` ou ausente | P | Com `true`, o controle de acesso não é aplicado | Cliente ainda sem credencial para | C |
| 4 | `setParameter.enableLocalhostAuthBypass` | `false` | O | Fecha a exceção que aceita acesso local sem usuário | Sem administrador criado antes, não há como entrar; só vale ao iniciar | R |
| 5 | `net.bindIp` | `localhost` e o endereço interno necessário; sem `0.0.0.0`, `::` ou `*` | F | Só a rede confiável alcança o banco | Cliente ou membro que usa outro endereço perde a conexão | S, C |
| 6 | `net.bindIpAll` | `false` ou ausente | O | `true` escuta em todos os endereços | Igual ao item anterior; não pode coexistir com `net.bindIp` | C |
| 7 | `net.tls.mode` | `requireTLS` | F | Só aceita conexão cifrada | Cliente sem TLS para; passar por `allowTLS` e `preferTLS` | S, C |
| 8 | `net.tls.disabledProtocols` | `TLS1_0,TLS1_1` | O | Tira protocolo obsoleto | Driver antigo não conecta; espaço depois da vírgula impede o servidor de subir | C |
| 9 | `net.tls.allowInvalidCertificates` | `false` ou ausente | P | `true` aceita certificado inválido entre servidores | Membro com certificado vencido ou de outra CA sai do cluster | C |
| 10 | `net.tls.allowInvalidHostnames` | `false` ou ausente | P | `true` aceita certificado de outro host | Membro cujo nome não está no certificado não conecta | C |
| 11 | `net.tls.allowConnectionsWithoutCertificates` | `false` ou ausente | P | `false` exige certificado do cliente | Cliente sem certificado para: conferir todos antes | C |
| 12 | `security.javascriptEnabled` | `false`, se ninguém usa | F | Menos código executável no servidor | `$where`, `$function`, `$accumulator` e `mapReduce` param de funcionar | S, C |
| 13 | `security.clusterIpSourceAllowlist` | lista das redes dos membros | F | Só esses endereços se autenticam como membro | Membro ou `mongos` fora da lista perde a comunicação; sem efeito se não houver autenticação | S, C |
| 14 | `auditLog.destination` | `file` ou `syslog` (só Enterprise) | F | Registra acesso e mudança administrativa | Uso de disco; `syslog` pode cortar a mensagem | S, C |

## Fontes

- **C**: https://www.mongodb.com/docs/manual/reference/configuration-options/
- **S**: https://www.mongodb.com/docs/manual/administration/security-checklist/
- **R**: https://www.mongodb.com/docs/manual/reference/parameters/

Conta própria do sistema para o serviço, permissão dos arquivos de dados e criptografia do disco também estão em
**S**, mas não aparecem no `mongod.conf`: são lacuna.
