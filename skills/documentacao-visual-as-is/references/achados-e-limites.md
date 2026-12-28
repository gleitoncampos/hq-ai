# Achados incidentais e limites honestos de captura

## Achados incidentais

É normal encontrar coisas fora do escopo: bug, valor técnico cru na UI, nomenclatura inconsistente
no próprio código-fonte, comportamento que contradiz suposição de outro documento.

- **Documentar, nunca corrigir.**
- Distinguir explicitamente achado que **confirma** algo já mapeado de achado **novo** — evita
  duplicar investigação e deixa claro o que é inédito.
- Se o achado **contradiz** uma suposição anterior (de outro documento, de outra pessoa ou sua
  mesma numa etapa anterior), reportar a contradição de forma explícita — nunca silenciar a
  divergência por ser inconveniente.

## Limites honestos — quando parar de tentar capturar

Casos legítimos de "não capturável localmente" (documentar o motivo específico, nunca forçar
captura fabricada):

- depende de hardware real com múltiplas variações (ex.: vários dispositivos de câmera/áudio
  conectados);
- depende de ação de terceiro/provedor externo ativa no momento;
- depende de dado real de produção sem equivalente mockável razoável (ex.: mídia ou identidade
  visual real de um cliente);
- depende de timing/rede real que não se comporta igual em ambiente local;
- é código morto confirmado — só com evidência real (nenhuma chamada que instancie aquele estado
  em lugar nenhum do código), nunca por suposição.

Em todos os casos o motivo específico entra no índice.
