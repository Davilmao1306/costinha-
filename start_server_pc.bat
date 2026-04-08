@echo off
setlocal

REM PC 1 = servidor, gateway, atuadores e interface
REM Ajuste as portas se precisar

set SERVER_HOST=0.0.0.0
set SERVER_PORT=5000
set HTTP_URL=http://127.0.0.1:%SERVER_PORT%
set UDP_PORT=5001
set ENABLE_UDP_LISTENER=0
set RESET_DATA_ON_START=1
set ALARME_IP=127.0.0.1
set RESFRIAMENTO_IP=127.0.0.1

REM Informe o IP:porta do sensor de temperatura no PC 2
set SENSORES_TEMP_ENDPOINTS=192.168.0.20:7000

set SERVER_URL=http://127.0.0.1:%SERVER_PORT%

start "Servidor HTTP" cmd /k "cd /d %~dp0 && python server\server.py"
start "Gateway UDP" cmd /k "cd /d %~dp0 && python gateway\gateway.py"
start "Alarme" cmd /k "cd /d %~dp0 && python services\atuadores\alarme.py"
start "Resfriamento" cmd /k "cd /d %~dp0 && python services\atuadores\resfriamento.py"
start "Interface" cmd /k "cd /d %~dp0 && python interface\cliente.py"

echo Processos iniciados no PC servidor.
echo Interface: %SERVER_URL%
