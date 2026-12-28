# Como contribuir

## Propor mudança

Abra uma issue para discutir ou um PR com a mudança. Antes do PR, rode o gate público.

## Gate público

Na raiz do repo:

```sh
python3 -m unittest discover -s tests && python3 scripts/esquema.py && python3 scripts/roteamento.py
```

Precisa sair com rc 0. O `scripts/roteamento.py` regrava o `ROTEAMENTO.md`: se ele mudar, inclua no PR. Dois testes aparecem como `skipped`: dependem de uma origem privada do mantenedor e pulam sem ela; é esperado.

## Regras

- Agente segue o `ESQUEMA.md`.
- Nome de agente é personagem Marvel: só o nome de herói, em inglês, em kebab-case.
- Skill de terceiro nunca entra no repo: declare em `dependencias.json`.
- Agente de apoio só despacha com o par `[apoio, alvo]` em `apoio-despachos.json`.
- Texto em pt-BR.
- Plano e spec não entram no repo.

## Checagem de termos (opcional)

Para conferir que nenhum termo da sua própria lista aparece nos arquivos nem no histórico:

```sh
python3 scripts/verificar.py --termos <sua-lista> --historico .
```
