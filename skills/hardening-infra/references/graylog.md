# Graylog

Documentação lida em 2026-12-29: **Graylog 7.2 (a versão `current` na data)**. O endereço `current` muda de versão com o tempo; a página traz o seletor.

Base do valor: **F** = o fabricante recomenda no texto; **P** = é o padrão do fabricante, e o achado é ter
saído dele; **O** = opção documentada, e o valor é critério desta skill: a proposta diz isso.

| # | Opção | Valor recomendado | Base | Motivo | Risco de aplicar | Fonte |
|---|---|---|---|---|---|---|
| 1 | `http_enable_tls`, com `http_tls_cert_file` e `http_tls_key_file` | `true`, ou TLS num proxy na frente | F | Evita leitura e falsificação de requisição; o padrão é `false` | Endereço passa a `https`: nós, coletores e `http_external_uri` mudam junto | R, T |
| 2 | `http_bind_address` | endereço interno, ou `127.0.0.1:9000` com proxy na mesma máquina | P | Tela e API só onde precisam ser alcançadas | Outros nós e usuários que usam o endereço antigo perdem o acesso | R |
| 3 | `http_publish_uri` | endereço do nó em `https://`, nunca curinga | F | É por ele que os nós se falam | Endereço errado tira o nó da comunicação do cluster | R |
| 4 | `http_enable_cors` | `false` | P | `true` libera cliente JavaScript de fora a chamar a API | Aplicação web que chama a API direto do navegador para | R |
| 5 | `trusted_proxies` | só o endereço do proxy, sem faixa larga | O | Quem está na lista pode forjar o IP de origem no `X-Forwarded-For` | Proxy fora da lista: o log mostra o IP dele, e o login por cabeçalho para | R, H |
| 6 | `enabled_tls_protocols` | `TLSv1.2,TLSv1.3` ou ausente | F | O fabricante mantém o padrão seguro; mudar só por sistema legado | Emissor de log antigo para de conectar | R |
| 7 | `mongodb_uri` | com usuário e, se o MongoDB exige TLS, `tls=true` | O | O padrão conecta sem usuário | Credencial errada impede o Graylog de subir; criar o usuário antes | R |
| 8 | `elasticsearch_hosts` | `https://`, com credencial em cada nó | O | O padrão é `http` sem usuário | CA não confiada ou credencial errada: o Graylog para de gravar e de pesquisar | R |
| 9 | `transport_email_use_tls` | `true` | P | Credencial e alerta por e-mail saem cifrados | Servidor de e-mail sem TLS: o alerta não sai | R |
| 10 | `allowed_auxiliary_paths` | só as pastas de arquivo auxiliar | F | Limita que arquivo do servidor o usuário consegue escolher | Tabela de consulta com CSV fora da lista para | R |
| 11 | `allow_leading_wildcard_searches` | `false` | F | Busca que começa com curinga pode esgotar o cluster | Busca salva que começa com `*` deixa de funcionar | R |
| 12 | `root_username` | diferente de `admin` | O | O padrão é nome conhecido | Script que entra com `admin` para; muda no arquivo, não na tela | R |

## Fontes

- **R**: https://go2docs.graylog.org/current/setting_up_graylog/server_configuration_settings_reference.htm
- **T**: https://go2docs.graylog.org/current/setting_up_graylog/secure_graylog_interface_with_tls.htm
- **H**: https://go2docs.graylog.org/current/setting_up_graylog/trusted_header_authentication.htm

`password_secret` pede ao menos 64 caracteres (**R**) e é igual em todos os nós. O valor sai do export: a pessoa
confere o tamanho. Trocar depois de instalado invalida sessões e valores cifrados no banco.
