# type: ignore
import machine, time, ubinascii, ujson, gc
import usocket as socket
import network
from machine import Pin, ADC, PWM, SoftI2C   # SoftI2C é mais estável no Wokwi
from umqtt.simple import MQTTClient           # ← CORRETO para MicroPython 1.28
import dht
import ssd1306

# =============================================================================
# CONFIGURAÇÕES - ALTERE AQUI
# =============================================================================
WIFI_SSID  = "Wokwi-GUEST"   # No Wokwi: sempre "Wokwi-GUEST" sem senha
WIFI_PASS  = ""

MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT   = 1883
# ⚠️ IMPORTANTE: mude para algo único seu (ex: "esp32_fernando_2025")
# Dois clientes com mesmo ID se desconectam mutuamente!
CLIENT_ID = "esp32_" + ubinascii.hexlify(machine.unique_id()).decode()
USAR_MQTT = True

TOPIC_PUB_TEMP   = b"casa/sensor/temperatura"
TOPIC_PUB_UMID   = b"casa/sensor/umidade"
TOPIC_PUB_LUZ    = b"casa/sensor/luminosidade"
TOPIC_PUB_GAS    = b"casa/sensor/gas"
TOPIC_PUB_PIR    = b"casa/sensor/movimento"
TOPIC_PUB_ALERT  = b"casa/alerta"
TOPIC_PUB_STATUS = b"casa/status/atuadores"
TOPIC_SUB        = b"casa/cmd/#"

# =============================================================================
# HARDWARE - PINOS (compatível com o diagram.json)
# =============================================================================
led_sala   = Pin(2,  Pin.OUT)
led_quarto = Pin(4,  Pin.OUT)

# Buzzer com PWM no pino 19
buzzer = PWM(Pin(19), freq=1000)
buzzer.duty(0)   # começa desligado

# Servo no pino 18
servo = PWM(Pin(18), freq=50)

# Sensores
sensor_dht = dht.DHT22(Pin(15))

adc_ldr = ADC(Pin(34))
adc_ldr.atten(ADC.ATTN_11DB)   # ← ATTN (não ATTEN) - correto para v1.28

adc_mq2 = ADC(Pin(35))
adc_mq2.atten(ADC.ATTN_11DB)

pir = Pin(14, Pin.IN)

# OLED via SoftI2C (mais compatível com Wokwi)
i2c  = SoftI2C(scl=Pin(22), sda=Pin(21), freq=400000)
oled = ssd1306.SSD1306_I2C(128, 64, i2c, addr=0x3c)

# =============================================================================
# ESTADO DOS ATUADORES
# =============================================================================
status = {"led_sala": 0, "led_quarto": 0, "buzzer": 0, "servo": 0}

def controlar_servo(angulo):
    angulo = max(0, min(180, int(angulo)))
    status["servo"] = angulo
    duty = int(20 + (angulo / 180) * 100)
    servo.duty(duty)

def ligar_buzzer():
    buzzer.freq(1000)
    buzzer.duty(512)

def desligar_buzzer():
    buzzer.duty(0)

# =============================================================================
# OLED - DISPLAY
# =============================================================================
def mostrar_oled(l1, l2, l3="", l4=""):
    oled.fill(0)
    oled.text("SISTEMA DOMOTICA", 0, 0)
    oled.hline(0, 11, 128, 1)
    oled.text(l1, 0, 16)
    oled.text(l2, 0, 28)
    if l3: oled.text(l3, 0, 40)
    if l4: oled.text(l4, 0, 52)
    oled.show()

mostrar_oled("Iniciando...", "Aguarde WiFi...")

# =============================================================================
# WI-FI
# =============================================================================
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(WIFI_SSID, WIFI_PASS)

tentativas = 0
while not wlan.isconnected() and tentativas < 20:
    time.sleep(0.5)
    tentativas += 1
    print(".", end="")

print()
if wlan.isconnected():
    ip_local = wlan.ifconfig()[0]
    print("WiFi OK:", ip_local)
    mostrar_oled("WiFi Conectado!", "IP:", ip_local)
    time.sleep(1)
else:
    ip_local = "0.0.0.0"
    print("WiFi FALHOU")
    mostrar_oled("WiFi FALHOU!", "Sem conexao")
    time.sleep(2)

# =============================================================================
# MQTT - CALLBACK DE COMANDOS RECEBIDOS
# =============================================================================
def receber_mqtt(topic, msg):
    topico   = topic.decode("utf-8")
    mensagem = msg.decode("utf-8").strip()
    print("MQTT <<<", topico, "->", mensagem)

    if "led_sala" in topico:
        status["led_sala"] = 1 if mensagem in ("1","on","ligar") else 0
        led_sala.value(status["led_sala"])

    elif "led_quarto" in topico:
        status["led_quarto"] = 1 if mensagem in ("1","on","ligar") else 0
        led_quarto.value(status["led_quarto"])

    elif "buzzer" in topico:
        status["buzzer"] = 1 if mensagem in ("1","on","ligar") else 0
        if status["buzzer"]: ligar_buzzer()
        else:                desligar_buzzer()

    elif "servo" in topico or "janela" in topico:
        if mensagem in ("1", "on", "ligar", "abrir"):
            controlar_servo(180)
        elif mensagem in ("0", "off", "desligar", "fechar"):
            controlar_servo(0)
        else:
            controlar_servo(mensagem)

# =============================================================================
# MQTT - CONEXÃO
# =============================================================================
client = None

def conectar_mqtt():
    global client
    try:
        client = MQTTClient(CLIENT_ID, MQTT_BROKER, port=MQTT_PORT, keepalive=60)
        client.set_callback(receber_mqtt)
        client.connect()
        client.subscribe(TOPIC_SUB)
        print("MQTT conectado:", MQTT_BROKER)
        mostrar_oled("WiFi OK", "MQTT Conectado!", ip_local)
        time.sleep(1)
        return True
    except Exception as e:
        print("MQTT falhou:", e)
        mostrar_oled("WiFi OK", "MQTT falhou!", str(e)[:16])
        return False

# =============================================================================
# SERVIDOR WEB EMBARCADO
# =============================================================================
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("", 80))
server.listen(2)
server.setblocking(False)   # não bloqueia o loop principal

def pagina_html():
    # Monta HTML com estado atual dos atuadores
    def btn(dev, val_atual):
        novo = "0" if val_atual else "1"
        css  = "off" if val_atual else "on"
        txt  = "DESLIGAR" if val_atual else "LIGAR"
        return "<a href='/?dev={}&val={}'><button class='btn {}'>{}</button></a>".format(dev, novo, css, txt)

    return (
        "<!DOCTYPE html><html><head>"
        "<meta charset='UTF-8'><title>ESP32 Home</title>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<style>"
        "body{font-family:Arial;background:#f0f0f0;text-align:center;padding:20px}"
        ".box{max-width:420px;margin:auto;background:white;padding:20px;border-radius:12px;box-shadow:0 4px 10px rgba(0,0,0,.15)}"
        "h2{color:#2c3e50}.lbl{font-size:.85rem;color:#666;margin-top:12px}"
        ".btn{width:100%;padding:12px;margin:4px 0;font-weight:bold;border:none;border-radius:6px;cursor:pointer;color:white;font-size:1rem}"
        ".on{background:#27ae60}.off{background:#e74c3c}"
        ".srv{width:30%;background:#2980b9;margin:4px}"
        "hr{margin:16px 0;border:none;border-top:1px solid #ddd}"
        "</style></head><body><div class='box'>"
        "<h2>&#127968; Casa Inteligente</h2><hr>"
        "<p class='lbl'>LED SALA: <b>{}</b></p>{}".format(
            "LIGADO" if status["led_sala"] else "DESLIGADO", btn("led_sala", status["led_sala"])) +
        "<p class='lbl'>LED QUARTO: <b>{}</b></p>{}".format(
            "LIGADO" if status["led_quarto"] else "DESLIGADO", btn("led_quarto", status["led_quarto"])) +
        "<p class='lbl'>ALARME: <b>{}</b></p>{}".format(
            "ATIVO" if status["buzzer"] else "INATIVO", btn("buzzer", status["buzzer"])) +
        "<p class='lbl'>SERVO (JANELA): <b>{}°</b></p>".format(status["servo"]) +
        "<a href='/?dev=servo&val=0'><button class='btn srv'>0°</button></a>"
        "<a href='/?dev=servo&val=90'><button class='btn srv'>90°</button></a>"
        "<a href='/?dev=servo&val=180'><button class='btn srv'>180°</button></a>"
        "<hr><small>IP: {}</small>".format(ip_local) +
        "</div></body></html>"
    )

def handle_http(conn):
    try:
        req = conn.recv(1024).decode("utf-8", "ignore")
        if "GET" not in req:
            conn.close()
            return
        # Processa comandos da URL
        if "dev=" in req:
            if "dev=led_sala"   in req: status["led_sala"]   = 1 if "val=1" in req else 0; led_sala.value(status["led_sala"])
            if "dev=led_quarto" in req: status["led_quarto"] = 1 if "val=1" in req else 0; led_quarto.value(status["led_quarto"])
            if "dev=buzzer"     in req:
                status["buzzer"] = 1 if "val=1" in req else 0
                if status["buzzer"]: ligar_buzzer()
                else:                desligar_buzzer()
            if "dev=servo" in req:
                if   "val=180" in req: controlar_servo(180)
                elif "val=90"  in req: controlar_servo(90)
                else:                  controlar_servo(0)
        # Envia resposta
        html = pagina_html().encode()
        conn.send(b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n")
        conn.sendall(html)
    except Exception as e:
        print("HTTP err:", e)
    finally:
        conn.close()

# =============================================================================
# LOOP PRINCIPAL
# =============================================================================
ultimo_envio = 0
INTERVALO    = 4000   # ms entre leituras

print("\nLoop iniciado. Acesse: http://localhost:8180  (Wokwi)")
print("MQTT Client ID:", CLIENT_ID)

if USAR_MQTT and wlan.isconnected():
    conectar_mqtt()
else:
    print("MQTT desativado ou WiFi indisponivel; servidor web continua ativo.")

while True:
    agora = time.ticks_ms()

    # 1. Servidor Web (não bloqueante)
    try:
        conn, addr = server.accept()
        conn.setblocking(True)
        handle_http(conn)
    except OSError:
        pass

    # 2. Mensagens MQTT recebidas
    if client:
        try:
            client.check_msg()
        except Exception as e:
            print("MQTT check_msg err:", e)
            time.sleep(2)
            conectar_mqtt()

    # 3. Leitura de sensores periódica
    if time.ticks_diff(agora, ultimo_envio) > INTERVALO:
        ultimo_envio = agora

        # Lê DHT22
        try:
            sensor_dht.measure()
            temp = sensor_dht.temperature()
            umid = sensor_dht.humidity()
        except:
            temp, umid = 0.0, 0.0

        lux      = adc_ldr.read()
        presenca = pir.value()
        gas      = adc_mq2.read()

        dados = {
            "temperatura": temp,
            "umidade":     umid,
            "luminosidade": lux,
            "presenca":    presenca,
            "gas":         gas
        }

        # Publica sensores via MQTT nos topicos usados pelo Node-RED
        if client:
            try:
                client.publish(TOPIC_PUB_TEMP, str(temp))
                client.publish(TOPIC_PUB_UMID, str(umid))
                client.publish(TOPIC_PUB_LUZ, str(lux))
                client.publish(TOPIC_PUB_GAS, str(gas))
                client.publish(TOPIC_PUB_PIR, str(presenca))
                client.publish(TOPIC_PUB_STATUS, ujson.dumps({
                    "led_sala": status["led_sala"],
                    "led_quarto": status["led_quarto"],
                    "buzzer": status["buzzer"],
                    "janela": 1 if status["servo"] > 0 else 0,
                    "servo": status["servo"]
                }))
            except Exception as e:
                print("Pub err:", e)

        # Verifica alertas
        alerta = None
        if temp > 45.0:    alerta = {"status":"PERIGO","motivo":"Alta Temperatura","valor":temp}
        elif gas > 2800:   alerta = {"status":"PERIGO","motivo":"Vazamento de Gas","valor":gas}
        elif presenca == 1: alerta = {"status":"AVISO", "motivo":"Invasao Detectada","valor":1}

        if alerta:
            if client:
                try: client.publish(TOPIC_PUB_ALERT, "{}: {} ({})".format(alerta["status"], alerta["motivo"], alerta["valor"]))
                except: pass
            mostrar_oled(
                "!! ALERTA !!",
                alerta["motivo"][:16],
                "Gas:{} T:{:.0f}C".format(gas, temp),
                "PIR:{}".format(presenca)
            )
        else:
            mostrar_oled(
                "T:{:.1f}C  U:{:.0f}%".format(temp, umid),
                "Luz: {}".format(lux),
                "Gas: {}".format(gas),
                "PIR:{} Srv:{}".format(presenca, status["servo"])
            )

        gc.collect()

    time.sleep_ms(50)
