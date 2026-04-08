@echo off
setlocal

REM PC 2 = sensores
REM Troque pelo IP real do PC 1 na rede local
set SERVER_PC_IP=192.168.0.10

set SERVER_IP=%SERVER_PC_IP%
set UDP_PORT=5001
set INTERVALO_ENVIO=0.5
set TCP_PORT=7000

start "Sensor Temperatura" cmd /k "cd /d %~dp0 && set SENSOR_ID=sensor_temp_1 && python services\sensores\temperatura.py"
start "Sensor Umidade" cmd /k "cd /d %~dp0 && set SENSOR_ID=sensor_umidade_1 && python services\sensores\umidade.py"

echo Sensores iniciados apontando para %SERVER_PC_IP%:%UDP_PORT%
