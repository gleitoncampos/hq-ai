# Escada de fidelidade do mock

Nem todo estado precisa do mesmo nível de simulação. Comece pelo degrau mais simples que sustente
o estado-alvo e só suba quando o resultado do anterior for visivelmente insuficiente — não pule
direto para o degrau mais caro "para garantir".

1. **Resposta HTTP estática** (status code + payload fixo) — cobre a maioria dos estados de
   erro/sucesso simples.
2. **Resposta HTTP condicional por parâmetro de entrada** (sufixo de URL, query string, corpo da
   requisição) — quando o mesmo endpoint precisa devolver estados diferentes conforme o cenário.
3. **Conexão persistente simulada** (WebSocket e afins) — quando o estado depende de push
   assíncrono do servidor (fila, notificação em tempo real).
4. **Serviço real rodando localmente**, quando existe versão self-hosted/dev do provedor real —
   vale o esforço quando o estado é central ao sistema e um mock raso sacrificaria fidelidade
   demais (ex.: uma tela de chamada de vídeo com controles reais só existe de verdade com
   negociação real acontecendo). Não presuma que subir o serviço real é impossível sem tentar —
   costuma ser o degrau que rende o material mais completo.
