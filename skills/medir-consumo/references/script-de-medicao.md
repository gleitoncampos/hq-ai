# Script de medição: procedimento e leitura da saída

Script: `scripts/medir_consumo.py`.

## Três filtros antes de contar

Os mesmos da ferramenta, para o número ser comparável:

1. linha que não seja `assistant` nem `user`, e linha marcada `isVirtual`;
2. linha marcada `isApiErrorMessage` — resposta que não chegou não custou;
3. turno sem `usage`. A chave do dedupe é `message.id`, com `uuid` como reserva.

## As duas regras que não mudam

1. **O script mora fora da pasta do transcript**, e o caminho medido entra como **argumento** —
   nunca `cd` para dentro da pasta de dados, nunca interpretador rodando a partir dela. Um
   `json.py` plantado ao lado do arquivo seria carregado no `import json`.
2. **Rodar com `python3 -I`** (modo isolado): ignora o diretório do script e o corrente no
   `sys.path`, e as variáveis de ambiente do usuário.

## Execução

```bash
python3 -I <pasta-da-skill>/scripts/medir_consumo.py "/caminho/do/<session-id>.jsonl"
```

## Como ler a saída

- **`ERRO`, código de saída 2, sem `TOTAL`:** o principal não tem turno com `usage`, ou despachou
  `Agent`/`Task` e não há arquivo de subagente. Medição inválida: não se entrega número, só o erro.
- **`despachos_main`** conta despachos do principal que não voltaram com erro;
  **`arquivos_subagente`**, os `.jsonl` achados. Menos arquivos que despachos sai como **`AVISO`** e
  vai como ressalva; mais arquivos é normal (subagente que despacha outro).
- **O nome de cada subagente é o `agentType`** do `.meta.json` ao lado do arquivo; sem ele, o nome
  do arquivo.
- Uma linha por arquivo (`main` e cada subagente), com bruto, ponderado, turnos e os quatro campos
  abertos — é a quebra que permite conferir o fechamento das colunas.
- A linha `TOTAL` traz bruto e ponderado no formato `total (main X + subagentes Y)`: o primeiro e
  o segundo dos três números do `SKILL.md`. ⚠️ **O ponderado sai arredondado em cada linha**: o
  fechamento das colunas se confere no **bruto**, que é inteiro.
- `turnos` é a contagem de atividades daquele agente — o terceiro número.
- `reserva_uuid`: linhas sem `message.id` que caíram no `uuid`. **Zero é o esperado**; acima, vai no
  pacote.
- `descartes`: linhas com `usage` e **nenhuma** das duas chaves, fora da soma. Zero é o esperado;
  acima, o total está **sub**-reportado e o número vai no pacote.
- **Confira os nomes listados.** `.jsonl` de procedência desconhecida sob a pasta da sessão **se
  relata**, não se soma em silêncio: o bruto dobraria sem ninguém ver.

## O que o script não faz

Não decide, não escreve arquivo, não acessa rede e não imprime conteúdo do transcript: lê `usage`,
`id`, `uuid`, os despachos (`tool_use` de `Agent`/`Task` e o `is_error` do retorno) e o `agentType`
do `.meta.json`; ignora o resto. Linha malformada é pulada de propósito — transcript truncado é
comum, e abortar trocaria um número parcial declarado por nenhum número.

Campo ausente conta como zero, mas **arquivo inteiro sem `usage` não é zero**: é ausência, e se
declara como tal.
