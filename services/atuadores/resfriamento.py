# =============================================================================
# RESFRIAMENTO.PY — Serviço de Resfriamento (TCP, porta 6001)
# =============================================================================
# Função:
#   Recebe comandos de resfriamento enviados pelo servidor central e os
#   executa: exibe alerta no terminal e notifica todos os sensores de
#   temperatura para que entrem no modo de resfriamento individualmente.
#
# Como funciona:
#   - Fica escutando conexões TCP na porta 6001 (aguarda o server.py)
#   - Ao receber um comando "RESFRIAMENTO", chama executar_resfriamento()
#   - Essa função exibe o alerta e conecta em cada sensor_temp via TCP
#     para enviar o comando {"acao": "RESFRIAMENTO"} diretamente a eles
#   - Cada sensor_temp recebe o comando e entra no modo de resfriamento
#     por TEMPO_RESFRIAMENTO segundos (controlado no próprio sensor)
#
# Fluxo de comunicação:
#   server.py       →  TCP (porta 6001)  →  resfriamento.py  (recebe comando)
#   resfriamento.py →  TCP (porta 7000)  →  sensor_temp.py   (notifica sensores)
#
# Diferença em relação ao alarme.py:
#   - alarme.py apenas exibe um alerta — não age sobre os sensores
#   - resfriamento.py age ativamente: conecta em cada sensor e muda seu
#     comportamento de simulação por um período determinado
# =============================================================================

import socket
import json
import os
from pathlib import Path
from datetime import datetime, timezone, timedelta

# ── Configuração do servidor TCP ──────────────────────────────────────────────
TCP_IP   = "0.0.0.0"  # Aceita conexões de qualquer interface de rede
TCP_PORT = 6001       # Porta onde este serviço aguarda comandos do server.py

# ── Persistência ──────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent.parent
ATUADORES_FILE = BASE_DIR / "data" / "atuadores.json"

# Fuso horário UTC-3 (Brasília) — usado em todos os timestamps
FUSO_BRASIL = timezone(timedelta(hours=-3))

# Garante que o diretório de dados existe antes de qualquer escrita
ATUADORES_FILE.parent.mkdir(exist_ok=True)

# Lista de endpoints dos sensores de temperatura.
# Para dois PCs, use IP:porta, ex: 192.168.0.20:7000,192.168.0.21:7000
SENSORES_TEMP_ENDPOINTS = os.environ.get("SENSORES_TEMP_ENDPOINTS", "").strip()
SENSORES_TEMP = os.environ.get("SENSORES_TEMP", "sensor_temp_1,sensor_temp_2,sensor_temp_3")
TCP_SENSOR_PORT = int(os.environ.get("TCP_SENSOR_PORT", 7000))


def carregar_endpoints_sensores():
    if SENSORES_TEMP_ENDPOINTS:
        endpoints = []
        for raw in SENSORES_TEMP_ENDPOINTS.split(","):
            raw = raw.strip()
            if not raw:
                continue
            host, _, port = raw.partition(":")
            endpoints.append((host.strip(), int(port or TCP_SENSOR_PORT)))
        return endpoints

    return [(host.strip(), TCP_SENSOR_PORT) for host in SENSORES_TEMP.split(",") if host.strip()]


# =============================================================================
# FUNÇÕES UTILITÁRIAS
# =============================================================================

# Retorna o instante atual formatado no fuso horário de Brasília
def timestamp_br():
    return datetime.now(FUSO_BRASIL).strftime("%Y-%m-%d %H:%M:%S.%f")


# Lê atuadores.json e retorna a lista de eventos; retorna [] se não existir
def carregar_atuadores():
    try:
        with open(ATUADORES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


# Acrescenta um evento de resfriamento ao arquivo atuadores.json
def salvar_atuacao(evento):
    historico = carregar_atuadores()
    historico.append(evento)
    with open(ATUADORES_FILE, "w", encoding="utf-8") as f:
        json.dump(historico, f, indent=2)


# =============================================================================
# NOTIFICAÇÃO DOS SENSORES
# =============================================================================

# Conecta em cada sensor_temp via TCP e envia o comando de resfriamento
def notificar_sensores():
    for sensor_host, sensor_port in carregar_endpoints_sensores():
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                # Timeout de 3s: se o sensor não responder, segue para o próximo
                s.settimeout(3)
                s.connect((sensor_host, sensor_port))
                s.sendall(json.dumps({"acao": "RESFRIAMENTO"}).encode("utf-8"))
                # Aguarda confirmação antes de fechar a conexão
                s.recv(1024)
                print(f"[RESFRIAMENTO] OK {sensor_host}:{sensor_port} notificado")
        except (socket.error, OSError) as e:
            # Sensor offline ou inacessível — loga e continua para os demais
            print(f"[RESFRIAMENTO] Falha ao notificar {sensor_host}:{sensor_port}: {e}")


# =============================================================================
# EXECUÇÃO DO RESFRIAMENTO
# =============================================================================

# Processa o comando recebido: exibe alerta no terminal e notifica os sensores
def executar_resfriamento(cmd):
    valor       = cmd.get("valor")        # Temperatura que disparou o resfriamento
    nome_sensor = cmd.get("nome_sensor")  # Sensor que detectou a temperatura crítica
    sensor      = cmd.get("sensor")       # Grandeza medida (sempre "temperatura" aqui)

    # Alerta visual no terminal simulando ações físicas de um sistema real
    print(f"\n{'='*40}")
    print(f"🌀 [RESFRIAMENTO] Temperatura crítica: {valor}°C")
    print(f"   Sensor: {nome_sensor} | Grandeza: {sensor}")
    # Dois alertas sonoros BEL — pode não funcionar em Docker sem TTY alocado
    print("\a\a")

    # Propaga o comando para todos os sensores de temperatura registrados
    notificar_sensores()


# =============================================================================
# SERVIDOR TCP — loop principal
# =============================================================================

# Cria e configura o socket TCP
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# SO_REUSEADDR: evita erro "address already in use" ao reiniciar o container
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind((TCP_IP, TCP_PORT))
# Fila de até 5 conexões pendentes enquanto a anterior é processada
sock.listen(5)

print(f"[RESFRIAMENTO] Escutando TCP na porta {TCP_PORT}...")
print(f"[RESFRIAMENTO] Sensores a notificar: {carregar_endpoints_sensores()}")

try:
    while True:
        # Bloqueia até o server.py conectar para enviar um comando
        conn, addr = sock.accept()
        with conn:
            data = conn.recv(1024)
            if data:
                try:
                    comando = json.loads(data.decode("utf-8"))
                    # Processa o resfriamento e notifica os sensores
                    executar_resfriamento(cmd=comando)
                    # Responde ao server.py confirmando o processamento
                    conn.sendall(b'{"status": "ok"}')
                except (json.JSONDecodeError, UnicodeDecodeError):
                    # Dados corrompidos ou encoding inesperado
                    conn.sendall(b'{"status": "erro"}')

except KeyboardInterrupt:
    # Ctrl+C: encerra, fechando o socket antes de sair
    print("\n[RESFRIAMENTO] Encerrando...")
    sock.close()
