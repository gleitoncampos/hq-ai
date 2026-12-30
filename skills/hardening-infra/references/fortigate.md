# FortiGate

Documentação lida em 2026-12-29: **FortiOS 7.6.0**. Para outra versão, trocar o número no endereço e conferir a opção.

Base do valor: **F** = o fabricante recomenda no texto; **P** = é o padrão do fabricante, e o achado é ter
saído dele; **O** = opção documentada, e o valor é critério desta skill: a proposta diz isso.

| # | Opção | Valor recomendado | Base | Motivo | Risco de aplicar | Fonte |
|---|---|---|---|---|---|---|
| 1 | `config system interface` / `allowaccess` | sem `http`, `https`, `ssh`, `telnet` e `snmp` em interface de internet | F | Gestão exposta é o primeiro alvo | Quem administra por essa interface perde o acesso: ter console ou outra interface testada | H, I |
| 2 | `config system admin` / `trusthost1` a `trusthost10` | só as redes de gestão, em todo administrador | F | O padrão aceita login de qualquer IPv4 | Administrador fora da faixa fica de fora, inclusive quem aplica | H, A |
| 3 | `config system admin` / `two-factor` | qualquer método diferente de `disable` | O | Senha vazada sozinha não entra; o padrão é `disable` | Sem o token entregue antes, o administrador não entra | A |
| 4 | `config system global` / `strong-crypto` | `enable` | F | Só cifras fortes em HTTPS, SSH e TLS | Cliente ou integração antiga para de conectar | H, G |
| 5 | `config system global` / `ssl-static-key-ciphers` | `disable` | F | Tira cifra sem sigilo futuro; o padrão é `enable` | Cliente TLS antigo para de conectar | H, G |
| 6 | `config system global` / `dh-params` | `8192` | F | Troca de chaves mais forte | Conexão mais lenta e possível recusa de cliente antigo | H |
| 7 | `config system global` / `admin-https-ssl-versions` | `tlsv1-2 tlsv1-3` | P | TLS 1.1 na tela de gestão é obsoleto | Navegador ou script antigo não abre a gestão | G |
| 8 | `config system global` / `admin-telnet` | `disable` | F | Telnet passa a senha em claro; o padrão é `enable` | Script que ainda usa telnet para | H, G |
| 9 | `config system global` / `admintimeout` | `5` ou menos | P | Sessão esquecida aberta dá acesso; menor é mais seguro | Sessão cai durante trabalho longo | G |
| 10 | `config system global` / `admin-lockout-threshold` e `admin-lockout-duration` | `3` ou menos e `60` ou mais | P | Limita tentativa de senha | Erro repetido, ou ataque, bloqueia administrador legítimo | G |
| 11 | `config system password-policy` / `status` e `minimum-length` | `enable` e o tamanho da política da empresa (mínimo aceito: `8`) | O | A política vem desligada | Senha atual fora da regra pode precisar de troca, também em chave de VPN IPsec se `apply-to` a incluir | P |
| 12 | `config system snmp user` / `security-level`, `auth-proto`, `priv-proto` | `auth-priv`, `sha` ou mais forte, `aes` ou mais forte; sem `config system snmp community` | F | SNMPv1 e v2c passam a comunidade em claro | O monitoramento para até ser trocado para SNMPv3 | H, S |
| 13 | `config log syslogd setting` / `mode` e `enc-algorithm` | `reliable` e `high` | F | Log sai cifrado; o padrão é UDP em claro | Se o coletor não aceita TLS, o log para de chegar | H, L |
| 14 | `config system global` / `private-data-encryption` | `enable`, depois de ler o risco | F | Senha e chave no backup deixam de usar chave conhecida | A partir da 7.6.1 a chave é aleatória: o backup não volta em outro equipamento, nem depois de desligar e ligar | H, G |
| 15 | `config vpn ssl settings` / `ssl-min-proto-ver` e `login-attempt-limit` | `tls1-2` ou `tls1-3`; diferente de `0` | P | `0` tira o limite de tentativas | Cliente de VPN antigo não conecta | V |

## Fontes

- **H**: https://docs.fortinet.com/document/fortigate/7.6.0/best-practices/555436/hardening
- **G**: https://docs.fortinet.com/document/fortigate/7.6.0/cli-reference/339914554/config-system-global
- **I**: https://docs.fortinet.com/document/fortigate/7.6.0/cli-reference/317104469/config-system-interface
- **A**: https://docs.fortinet.com/document/fortigate/7.6.0/cli-reference/390485493/config-system-admin
- **P**: https://docs.fortinet.com/document/fortigate/7.6.0/cli-reference/127236326/config-system-password-policy
- **S**: https://docs.fortinet.com/document/fortigate/7.6.0/cli-reference/292257317/config-system-snmp-user
- **L**: https://docs.fortinet.com/document/fortigate/7.6.0/cli-reference/141516630/config-log-syslogd-setting
- **V**: https://docs.fortinet.com/document/fortigate/7.6.0/cli-reference/114404382/config-vpn-ssl-settings

Fora do export, no mesmo guia **H**: firmware com suporte e na correção mais recente, aviso do PSIRT, política
de entrada local (`local-in-policy`) e backup cifrado. O `show` omite o que está no padrão; para ver tudo, a
pessoa exporta com `show full-configuration`.
