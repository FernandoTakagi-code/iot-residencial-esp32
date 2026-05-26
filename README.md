# 🏠 Sistema IoT Residencial — ESP32 + MicroPython + MQTT + Node-RED

![MicroPython](https://img.shields.io/badge/MicroPython-v1.28-blue?logo=python&logoColor=white)
![ESP32](https://img.shields.io/badge/ESP32-DevKit--C--v4-red?logo=espressif)
![MQTT](https://img.shields.io/badge/MQTT-HiveMQ-purple)
![Node--RED](https://img.shields.io/badge/Node--RED-3.x-darkred?logo=nodered)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Funcionando-brightgreen)

> Projeto acadêmico de automação residencial com ESP32 simulado no **Wokwi (VS Code)**, comunicação via **MQTT (HiveMQ)**, dashboard em **Node-RED**, registro em **Google Sheets** e alertas por **e-mail**.

---

## 📋 Índice

- [Visão Geral](#-visão-geral)
- [Funcionalidades](#-funcionalidades)
- [Hardware Simulado](#-hardware-simulado)
- [Arquitetura do Sistema](#-arquitetura-do-sistema)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Pré-requisitos](#-pré-requisitos)
- [Instalação e Configuração](#-instalação-e-configuração)
- [Tópicos MQTT](#-tópicos-mqtt)
- [Dashboard Node-RED](#-dashboard-node-red)
- [Google Sheets](#-google-sheets)
- [Alertas por E-mail](#-alertas-por-e-mail)
- [Como Usar](#-como-usar)
- [Demonstração](#-demonstração)
- [Tecnologias Utilizadas](#-tecnologias-utilizadas)
- [Autores](#-autores)

---

## 🎯 Visão Geral

Este projeto implementa um sistema completo de automação residencial utilizando:

- **ESP32** programado em **MicroPython**, simulado no **Wokwi for VS Code**
- **4 sensores** lendo dados ambientais em tempo real
- **4 atuadores** controlados remotamente via web e MQTT
- **Display OLED SSD1306** exibindo status e alertas
- **Broker MQTT HiveMQ** para comunicação bidirecional
- **Dashboard Node-RED** com gráficos, gauges e controle em tempo real
- **Google Sheets** registrando dados automaticamente a cada 2 horas
- **Alertas por e-mail** ao proprietário em situações de emergência

---

## ✅ Funcionalidades

| Funcionalidade | Descrição | Status |
|---|---|---|
| Leitura de sensores | DHT22, LDR, PIR, MQ-2 a cada 4s | ✅ |
| Controle de atuadores | Via página web embarcada e Node-RED | ✅ |
| Comunicação MQTT | Publish/Subscribe bidirecional | ✅ |
| Dashboard Node-RED | Gauges, gráficos, switches em tempo real | ✅ |
| Página web embarcada | Servidor HTTP no próprio ESP32 | ✅ |
| Display OLED | 2 páginas alternáveis com dados e alertas | ✅ |
| Google Sheets | Registro automático a cada 2 horas | ✅ |
| Alertas por e-mail | Notificação automática em emergências | ✅ |
| Alertas automáticos | Temperatura alta/baixa, gás, movimento | ✅ |

---

## 🔌 Hardware Simulado

### Sensores

| # | Sensor | GPIO | Mede |
|---|---|---|---|
| 1 | **DHT22** | GPIO 15 | Temperatura (°C) e Umidade (%) |
| 2 | **LDR** (Fotoresistor) | GPIO 34 | Luminosidade (valor ADC 0–4095) |
| 3 | **PIR HC-SR501** | GPIO 14 | Presença/Movimento (0 ou 1) |
| 4 | **MQ-2** | GPIO 35 | Gás inflamável e fumaça (ADC 0–4095) |

### Atuadores

| # | Atuador | GPIO | Controle |
|---|---|---|---|
| 1 | **LED Amarelo** (Sala) | GPIO 2 | Liga/Desliga via web e MQTT |
| 2 | **LED Azul** (Quarto) | GPIO 4 | Liga/Desliga via web e MQTT |
| 3 | **Buzzer** (Alarme) | GPIO 19 | Liga/Desliga + ativa automático com gás |
| 4 | **Servo Motor** (Janela) | GPIO 18 | Ângulo 0°, 90° ou 180° |
| 5 | **OLED SSD1306** | GPIO 21/22 (I2C) | Exibe dados e alertas |

### Limites de Alerta

| Sensor | Condição | Limite | Ação |
|---|---|---|---|
| DHT22 | Temperatura alta | > 45°C | Alerta MQTT + e-mail |
| DHT22 | Temperatura baixa | < 10°C | Alerta MQTT + e-mail |
| MQ-2 | Gás/Fumaça | ADC > 2800 | Alerta + Buzzer automático + e-mail |
| PIR | Movimento detectado | Qualquer | Alerta MQTT + e-mail |

---

## 🏗️ Arquitetura do Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                    WOKWI (VS Code)                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                      ESP32                               │  │
│  │  Sensores → Leitura → Lógica → MQTT Publish             │  │
│  │  MQTT Subscribe → Callback → Controla Atuadores         │  │
│  │  HTTP Server (porta 80) → Página Web Embarcada          │  │
│  │  OLED → Exibe dados e alertas                           │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │ MQTT (TCP/IP)
                         ▼
              ┌─────────────────────┐
              │   HiveMQ Broker     │
              │ broker.hivemq.com   │
              │    porta 1883       │
              └──────────┬──────────┘
                         │
                         ▼
              ┌─────────────────────┐
              │      Node-RED       │
              │  localhost:1880     │
              ├─────────────────────┤
              │  Dashboard /ui      │──► Gauges, Gráficos, Switches
              │  Fluxo de alertas   │──► E-mail (Gmail SMTP)
              │  Agendamento 2h     │──► Google Sheets (Apps Script)
              └─────────────────────┘
```

---

## 📁 Estrutura do Projeto

```
📦 iot-residencial-esp32/
├── 📄 main.py                          # Código principal (executa automaticamente)
├── 📄 diagram.json                     # Esquema de hardware do Wokwi
├── 📄 wokwi.toml                       # Configuração do simulador Wokwi
├── 📄 ssd1306.py                       # Driver do display OLED
├── 📁 nodered/
│   └── 📄 flows.json                   # Fluxos completos do Node-RED
├── 📁 docs/
│   └── 📄 google_apps_script.js        # Script para Google Sheets
│── 📄 README.md                        # Este arquivo
└── 📄 upload-wokwi.ps1                 # Para rodar o wokwi do VsCode
```

> ⚠️ O arquivo `ESP32_GENERIC-20260406-v1.28.0.bin` (firmware MicroPython) **não está incluído** no repositório por ser grande demais. Veja como baixá-lo em [Pré-requisitos](#-pré-requisitos).

---

## 📦 Pré-requisitos

### Software necessário

| Software | Versão | Download |
|---|---|---|
| VS Code | Qualquer | [code.visualstudio.com](https://code.visualstudio.com) |
| Extensão Wokwi for VS Code | Qualquer | Marketplace do VS Code |
| Node.js | 18+ | [nodejs.org](https://nodejs.org) |
| Node-RED | 3.x | `npm install -g node-red` |
| Python | 3.10+ | [python.org](https://python.org) |
| mpremote | Qualquer | `pip install mpremote` |

### Firmware MicroPython (obrigatório)

Baixe o firmware para ESP32 genérico:

🔗 **https://micropython.org/download/ESP32_GENERIC/**

Arquivo: `ESP32_GENERIC-20260406-v1.28.0.bin` (ou versão mais recente)

Coloque-o na **raiz do projeto**, junto com o `wokwi.toml`.

### Nodes Node-RED necessários

```bash
cd ~/.node-red
npm install node-red-dashboard
npm install node-red-node-email
```

---

## ⚙️ Instalação e Configuração

### 1. Clonar o repositório

```bash
git clone https://github.com/SEU_USUARIO/iot-residencial-esp32.git
cd iot-residencial-esp32
```

### 2. Baixar o firmware MicroPython

Baixe o `.bin` em [micropython.org/download/ESP32_GENERIC](https://micropython.org/download/ESP32_GENERIC/) e coloque na raiz do projeto:

```
iot-residencial-esp32/
├── ESP32_GENERIC-20260406-v1.28.0.bin   ← coloque aqui
├── main.py
├── wokwi.toml
...
```

### 3. Configurar o `boot.py`

Abra o `boot.py` e altere as variáveis no topo:

```python
# Linha ~30
WIFI_SSID   = "Wokwi-GUEST"   # No Wokwi: deixe assim. Hardware real: sua rede
WIFI_PASS   = ""              # No Wokwi: deixe vazio. Hardware real: sua senha
MQTT_BROKER = "broker.hivemq.com"
CLIENT_ID   = "esp32_SEU_NOME_aqui"  # ⚠️ MUDE para algo único!
```

> **Por que o CLIENT_ID precisa ser único?**
> O HiveMQ desconecta automaticamente dois clientes com o mesmo ID.
> Use algo como `esp32_joao_casa` ou `esp32_maria_iot`.

### 4. Rodar no Wokwi (VS Code)

```
1. Abra o VS Code
2. File → Open Folder → selecione a pasta do projeto
3. Abra o arquivo diagram.json
4. O simulador Wokwi abrirá automaticamente
5. Clique em ▶️ Play
6. Aguarde o terminal Wokwi mostrar: "=== Sistema IoT ==="
```

### 5. Configurar o Node-RED

```bash
# Inicie o Node-RED
node-red

# Acesse no browser
http://localhost:1880
```

Importe o fluxo:
- Menu ☰ → **Import** → cole o conteúdo de `nodered/flows.json` → **Import**
- Clique em **Deploy**

### 6. Configurar Google Sheets

```
1. Acesse script.google.com
2. Novo projeto → cole o conteúdo de docs/google_apps_script.js
3. Execute configurarPlanilha() (primeira vez)
4. Implantar → Novo deployment → App da Web
   - Execute como: Eu mesmo
   - Acesso: Qualquer pessoa
5. Copie a URL gerada
6. No Node-RED, abra o nó "POST Google Sheets Webhook"
7. Cole a URL no campo URL do nó
```

### 7. Configurar E-mail (Gmail)

No Node-RED, abra o nó **email** e configure:

```
Server:   smtp.gmail.com
Port:     465
Secure:   ✅ (TLS)
Userid:   seu.email@gmail.com
Password: [Senha de App - veja abaixo]
```

**Criar Senha de App no Gmail:**
1. Acesse [myaccount.google.com/security](https://myaccount.google.com/security)
2. Ative **Verificação em duas etapas**
3. Pesquise **"Senhas de app"**
4. Crie → nomeie "Node-RED" → copie a senha de 16 dígitos

---

## 📡 Tópicos MQTT

### ESP32 → Node-RED (Publish)

| Tópico | Tipo | Exemplo |
|---|---|---|
| `casa/iot/sensores` | JSON | `{"temperatura":27.5,"umidade":65,"luminosidade":1200,"presenca":0,"gas":320}` |
| `casa/iot/alertas` | JSON | `{"status":"PERIGO","motivo":"Alta Temperatura","valor":46.2}` |

### Node-RED → ESP32 (Subscribe)

| Tópico | Payload | Efeito |
|---|---|---|
| `casa/iot/atuadores/led_sala` | `1` ou `0` | Liga/desliga LED da sala |
| `casa/iot/atuadores/led_quarto` | `1` ou `0` | Liga/desliga LED do quarto |
| `casa/iot/atuadores/buzzer` | `1` ou `0` | Liga/desliga alarme |
| `casa/iot/atuadores/servo` | `0`, `90` ou `180` | Define ângulo da janela |

---

## 📊 Dashboard Node-RED

Acesse em: **http://localhost:1880/ui**

### Componentes

| Elemento | Tipo | Descrição |
|---|---|---|
| Temperatura | Gauge + Gráfico | 0–60°C, cores por zona |
| Umidade | Gauge | 0–100% |
| Luminosidade | Gauge | ADC 0–4095 |
| Gás/Fumaça | Gauge + Gráfico | ADC 0–4095, vermelho acima de 2800 |
| Movimento PIR | Texto | "Detectado!" ou "Nenhum" |
| Último Alerta | Texto | Mensagem do alerta mais recente |
| LED Sala | Switch | Liga/desliga remotamente |
| LED Quarto | Switch | Liga/desliga remotamente |
| Buzzer | Switch | Liga/desliga remotamente |
| Janela (Servo) | Switch + Slider | Abre/fecha ou define ângulo |

---

## 📊 Google Sheets

Os dados são registrados automaticamente via **Google Apps Script Webhook** a cada 2 horas pelo Node-RED.

### Aba "Sensores"

| Data/Hora | Temperatura | Umidade | Luminosidade | Gás | Alertas no Período |
|---|---|---|---|---|---|
| 25/05/2026 10:00 | 27.5 | 65 | 1200 | 320 | Nenhum |

### Aba "Alertas"

| Data/Hora | Tipo | Valor | Limite | Ação |
|---|---|---|---|---|
| 25/05/2026 14:23 | Alta Temperatura | 46.2°C | 45°C | E-mail enviado |

---

## 📧 Alertas por E-mail

O proprietário recebe um e-mail automático sempre que:

- 🔴 Temperatura ultrapassa **45°C**
- 💨 Nível de gás ultrapassa **ADC 2800**
- 👁️ **Movimento** é detectado pelo PIR

O e-mail inclui: tipo do alerta, valor lido, data/hora e link para o dashboard.

---

## 🚀 Como Usar

### Iniciar o sistema completo

```bash
# Terminal 1 - Node-RED
node-red

# Terminal 2 - (opcional) monitorar MQTT
# Use MQTT Explorer ou mosquitto_sub

# VS Code - abrir o simulador
# Abra diagram.json → clique ▶️ Play
```

### Controlar atuadores pela página web do ESP32

```
http://localhost:8180      ← no Wokwi VS Code
http://<IP_DO_ESP32>       ← no hardware real
```

### Controlar atuadores pelo Node-RED

```
http://localhost:1880/ui   ← dashboard com switches e slider
```

### Enviar comando MQTT manualmente (teste)

```bash
# Ligar LED da sala
mosquitto_pub -h broker.hivemq.com -t "casa/iot/atuadores/led_sala" -m "1"

# Abrir janela 90°
mosquitto_pub -h broker.hivemq.com -t "casa/iot/atuadores/servo" -m "90"
```

---

## 🎬 Demonstração

> 📹 Vídeo demonstrativo: [link do vídeo aqui]

### Screenshots

| Wokwi Simulando | Dashboard Node-RED | Página Web ESP32 |
|---|---|---|
| *(print do simulador)* | *(print do dashboard)* | *(print da página web)* |

---

## 🛠️ Tecnologias Utilizadas

| Tecnologia | Versão | Uso |
|---|---|---|
| MicroPython | v1.28 | Programação do ESP32 |
| Wokwi for VS Code | - | Simulação do hardware |
| MQTT | 3.1.1 | Comunicação IoT |
| HiveMQ | Public Broker | Broker MQTT gratuito |
| Node-RED | 3.x | Dashboard e automação |
| node-red-dashboard | 3.x | Interface gráfica |
| node-red-node-email | - | Envio de alertas |
| Google Apps Script | - | Webhook para Sheets |
| Google Sheets | - | Armazenamento de dados |
| Gmail SMTP | - | Notificações por e-mail |

---

## 👤 Autores

**Fernando Andrade**
- GitHub: [@SEU_USUARIO](https://github.com/SEU_USUARIO)
- E-mail: seu.email@exemplo.com

---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## 🙏 Agradecimentos

- [Wokwi](https://wokwi.com) — simulador ESP32 online e VS Code
- [HiveMQ](https://hivemq.com) — broker MQTT público gratuito
- [MicroPython](https://micropython.org) — Python para microcontroladores
- [Node-RED](https://nodered.org) — plataforma de automação visual

---

<div align="center">
  <sub>Projeto desenvolvido para a disciplina de IoT — 2026</sub>
</div>