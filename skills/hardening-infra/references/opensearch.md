# OpenSearch

Documentação lida em 2026-12-29: **OpenSearch 3.10**. Para outra versão, trocar o número no endereço.

Base do valor: **F** = o fabricante recomenda no texto; **P** = é o padrão do fabricante, e o achado é ter
saído dele; **O** = opção documentada, e o valor é critério desta skill: a proposta diz isso.

| # | Opção | Valor recomendado | Base | Motivo | Risco de aplicar | Fonte |
|---|---|---|---|---|---|---|
| 1 | `plugins.security.disabled` | `false` ou ausente | P | Com `true` não há autenticação, e o índice de segurança fica exposto | Religar exige reiniciar o cluster inteiro, e todo cliente passa a precisar de credencial | D |
| 2 | `plugins.security.ssl.http.enabled` | `true` | F | A camada REST vem sem TLS | Cliente em `http://` para | B, T |
| 3 | `plugins.security.allow_unsafe_democertificates` | `false` ou ausente | F | Certificado de demonstração é público | O nó não sobe se ainda usa o certificado de demonstração: trocar antes | S, B |
| 4 | `plugins.security.allow_default_init_securityindex` | `false`, depois da primeira carga | F | `true` pode iniciar com senha padrão conhecida | Cluster novo precisa do `securityadmin.sh` para carregar a configuração | S |
| 5 | `transport.ssl.enforce_hostname_verification` | `true` | P | Confere se o certificado é do nó que conecta | Nó cujo nome não está no certificado não entra no cluster | T |
| 6 | `plugins.security.ssl.http.enabled_protocols` e `plugins.security.ssl.transport.enabled_protocols` | `["TLSv1.3", "TLSv1.2"]` | O | A lista embutida ainda traz TLS 1.1 | Cliente antigo para; no `transport`, todos os nós precisam de um protocolo em comum | T |
| 7 | `plugins.security.ssl.http.clientauth_mode` | `REQUIRE` se todo cliente tem certificado; senão `OPTIONAL`, nunca `NONE` | O | Certificado de cliente é mais seguro que senha entre máquinas | Com `REQUIRE`, cliente sem certificado para, inclusive o Dashboards | T, B |
| 8 | `plugins.security.authcz.admin_dn` | só o DN do certificado de administração | O | Esse DN passa por cima dos papéis | Tirar um DN em uso quebra a automação que chama o `securityadmin.sh` | T |
| 9 | `plugins.security.restapi.roles_enabled` | só os papéis que administram a segurança | O | Esses papéis mudam usuário e permissão pela API | Quem perde o papel deixa de administrar usuário | S |
| 10 | `plugins.security.system_indices.enabled` | `true` | O | Protege índice interno de leitura por usuário comum | Ferramenta que lê índice interno com usuário comum para | S |
| 11 | `config.dynamic.http.anonymous_auth_enabled` (`config.yml`) | `false` | O | `true` deixa entrar sem credencial | Sonda ou painel que entra sem usuário para | C |
| 12 | `plugins.security.audit.type` | `internal_opensearch` ou `external_opensearch` | O | Sem destino, a auditoria não grava nada | Uso de disco e carga: o fabricante pede para registrar só o necessário | A, B |
| 13 | `config.audit.log_request_body` (`audit.yml`) | `false` | F | O corpo da requisição pode levar dado sensível ao log | Menos detalhe para investigar incidente | B, A |
| 14 | `network.host` | endereço interno do nó, sem `0.0.0.0` | O | `0.0.0.0` escuta em todas as interfaces | Cliente ou nó que usa outro endereço perde a conexão | N |

## Fontes

- **T**: https://docs.opensearch.org/3.10/security/configuration/tls/
- **B**: https://docs.opensearch.org/3.10/security/configuration/best-practices/
- **S**: https://docs.opensearch.org/3.10/install-and-configure/configuring-opensearch/security-settings/
- **D**: https://docs.opensearch.org/3.10/security/configuration/disable-enable-security/
- **C**: https://docs.opensearch.org/3.10/security/configuration/configuration/
- **A**: https://docs.opensearch.org/3.10/security/audit-logs/index/
- **N**: https://docs.opensearch.org/3.10/install-and-configure/configuring-opensearch/network-settings/

Trocar as senhas padrão de `internal_users.yml` (`admin`, `kibanaserver`, `logstash`) também está em **B**, mas o
hash sai do export: é lacuna a confirmar com a pessoa.
