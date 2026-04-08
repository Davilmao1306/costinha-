# TEC502 - Rota das Coisas

Projeto ajustado para rodar em dois computadores:

- `PC 1 (servidor)`: `server`, `gateway`, `alarme`, `resfriamento` e `interface`
- `PC 2 (sensores)`: sensores de `temperatura` e `umidade`

## Topologia recomendada

```text
PC 2 (sensores)                          PC 1 (servidor + interface)
temperatura.py ---- UDP:5001 ---------> gateway.py ---- HTTP:5000 ----> server.py
umidade.py -------- UDP:5001 ---------> gateway.py

interface/cliente.py ---- HTTP:5000 ----------------------------------> server.py
server.py ---------- TCP:6000 -----------------------------------------> alarme.py
server.py ---------- TCP:6001 -----------------------------------------> resfriamento.py
resfriamento.py ---- TCP:7000 -----------------------------------------> sensor_temp.py
```

## O que foi ajustado

- Separacao real entre recepcao UDP (`gateway`) e API HTTP (`server`)
- `server.py` configuravel por variaveis de ambiente
- `interface/cliente.py` sem IP fixo no codigo
- rota `POST /limpar` implementada no servidor
- `GET /historico` com filtros opcionais `segundos` e `limite`
- `resfriamento.py` preparado para notificar sensores por `IP:porta`
- scripts `.bat` para subir o projeto em Windows nos dois PCs

## Como executar no PC 1

1. Copie a pasta do projeto para o computador servidor.
2. Descubra o IP do PC 1 na rede local.
3. Edite `start_server_pc.bat` se quiser trocar portas.
4. Execute `start_server_pc.bat`.

Por padrao:

- API HTTP: `http://127.0.0.1:5000`
- Gateway UDP: `porta 5001`
- Alarme TCP: `porta 6000`
- Resfriamento TCP: `porta 6001`

## Como executar no PC 2

1. Copie a mesma pasta do projeto para o computador dos sensores.
2. Edite `start_sensor_pc.bat`.
3. Troque `SET SERVER_PC_IP=192.168.0.10` pelo IP real do PC 1.
4. Execute `start_sensor_pc.bat`.

## Variaveis de ambiente principais

- `SERVER_URL`: URL HTTP usada pela interface
- `SERVER_HOST`: host HTTP do servidor
- `SERVER_PORT`: porta HTTP do servidor
- `HTTP_URL`: URL do `server` usada pelo `gateway`
- `UDP_PORT`: porta UDP do `gateway`
- `ENABLE_UDP_LISTENER`: ativa escuta UDP direta no `server`
- `RESET_DATA_ON_START`: limpa `data/*.json` ao iniciar
- `ALARME_IP`: host do servico de alarme
- `RESFRIAMENTO_IP`: host do servico de resfriamento
- `SENSORES_TEMP_ENDPOINTS`: lista `host:porta` dos sensores de temperatura

Exemplo:

```bat
SET SERVER_URL=http://127.0.0.1:5000
SET HTTP_URL=http://127.0.0.1:5000
SET ENABLE_UDP_LISTENER=0
SET SENSORES_TEMP_ENDPOINTS=192.168.0.20:7000
```

## Compatibilidade com o barema

O projeto agora atende tecnicamente aos requisitos funcionais que aparecem no codigo e no enunciado informado por voce:

- sensores e servidor podem ficar em maquinas diferentes
- interface pode rodar na mesma maquina do servidor
- comunicacao usa protocolos distintos de forma coerente: UDP, HTTP e TCP
- ha monitoramento, historico, atuadores e acionamento manual

## Pendencia importante

Nao consegui extrair automaticamente o texto do PDF no ambiente atual, entao a verificacao do barema foi feita pela estrutura esperada do problema e pelos requisitos funcionais do codigo. Se voce quiser, no proximo passo eu posso fazer uma checagem item a item do PDF assim que voce me mandar o texto copiado dele ou algumas capturas das paginas do barema.
