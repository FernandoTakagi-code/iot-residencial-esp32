# 🏠 Sistema IoT Residencial — ESP32 + MicroPython + MQTT + Node-RED

![MicroPython](https://img.shields.io/badge/MicroPython-v1.28-blue?logo=python&logoColor=white)
![ESP32](https://img.shields.io/badge/ESP32-DevKit--C--v4-red?logo=espressif)
![MQTT](https://img.shields.io/badge/MQTT-HiveMQ-purple)
![Node--RED](https://img.shields.io/badge/Node--RED-3.x-darkred?logo=nodered)
![Wokwi](https://img.shields.io/badge/Simulado-Wokwi_VSCode-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Funcionando-brightgreen)

> Projeto acadêmico de automação residencial com ESP32 simulado no **Wokwi (VS Code)**, comunicação via **MQTT (HiveMQ)**, dois dashboards (Node-RED padrão + HTML customizado), registro em **Google Sheets**, alertas por **e-mail** e página web embarcada no próprio ESP32.

---

## 📋 Índice

- [Visão Geral](#-visão-geral)
- [Funcionalidades](#-funcionalidades)
- [Hardware Simulado](#-hardware-simulado)
- [Arquitetura do Sistema](#-arquitetura-do-sistema)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Pré-requisitos](#-pré-requisitos)
- [Instalação e Configuração](#-instalação-e-configuração)
- [Como Rodar](#-como-rodar)
- [Tópicos MQTT](#-tópicos-mqtt)
- [Endpoints HTTP](#-endpoints-http)
- [Dashboards](#-dashboards)
- [Google Sheets](#-google-sheets)
- [Alertas por E-mail](#-alertas-por-e-mail)
- [Demonstração](#-demonstração)
- [Tecnologias Utilizadas](#-tecnologias-utilizadas)
- [Autores](#-autores)

---

## 🎯 Visão Geral

Este projeto implementa um sistema completo de automação residencial utilizando:

- **ESP32** programado em **MicroPython v1.28**, simulado no **Wokwi for VS Code**
- **4 sensores** lendo dados ambientais em tempo real (DHT22, LDR, PIR, MQ-2)
- **4 atuadores** controlados remotamente via web e MQTT
- **Display OLED SSD1306** exibindo status e alertas em tempo real
- **Broker MQTT HiveMQ** para comunicação bidirecional
- **Dashboard Node-RED padrão** (`/ui`) com gauges e gráficos
- **Dashboard HTML customizado** (`/dashboard`) com interface dark mode e sparklines
- **Página web embarcada** no próprio ESP32 com controle dos atuadores
- **Google Sheets** registrando dados automaticamente a cada 2 horas
- **Alertas por e-mail** ao proprietário em situações de emergência
- **Script PowerShell** (`upload-wokwi.ps1`) para envio automático ao simulador

---

## ✅ Funcionalidades

| Funcionalidade | Descrição | Status |
|---|---|---|
| Leitura de sensores | DHT22, LDR, PIR, MQ-2 a cada 4s | ✅ |
| Controle de atuadores | Via página web embarcada e Node-RED | ✅ |
| Comunicação MQTT | Publish/Subscribe bidirecional | ✅ |
| Dashboard Node-RED `/ui` | Gauges, gráficos, switches em tempo real | ✅ |
| Dashboard HTML `/dashboard` | Interface dark mode com sparklines e Chart.js | ✅ |
| Página web embarcada ESP32 | Servidor HTTP na porta 80 com controle completo | ✅ |
| Display OLED SSD1306 | Dados dos sensores e alertas em tempo real | ✅ |
| Google Sheets | Registro automático a cada 2 horas via webhook | ✅ |
| Alertas por e-mail | Notificação automática em emergências via Gmail | ✅ |
| Alertas automáticos | Temperatura alta/baixa, gás, movimento | ✅ |
| Script de upload | `.\upload-wokwi.ps1 -Run` envia arquivos ao Wokwi | ✅ |
| Endpoints REST | `/sensores` (JSON) e `/cmd/:a/:v` (comandos) | ✅ |

---

## 🔌 Hardware Simulado

### Sensores

| # | Sensor | GPIO | Mede |
|---|---|---|---|
| 1 | **DHT22** | GPIO 15 | Temperatura (°C) e Umidade (%) |
| 2 | **LDR** (Fotoresistor) | GPIO 34 | Luminosidade (ADC 0–4095) |
| 3 | **PIR HC-SR501** | GPIO 14 | Presença/Movimento (0 ou 1) |
| 4 | **MQ-2** | GPIO 35 | Gás inflamável e fumaça (ADC 0–4095) |

### Atuadores

| # | Atuador | GPIO | Controle |
|---|---|---|---|
| 1 | **LED Amarelo** (Sala) | GPIO 2 | Liga/Desliga via web e MQTT |
| 2 | **LED Azul** (Quarto) | GPIO 4 | Liga/Desliga via web e MQTT |
| 3 | **Buzzer** (Alarme) | GPIO 19 | Liga/Desliga + ativa automático com gás |
| 4 | **Servo Motor** (Janela) | GPIO 18 | Ângulo 0°, 90° ou 180° |
| 5 | **OLED SSD1306 128×64** | GPIO 21/22 (I2C) | Exibe dados e alertas |

### Limites de Alerta

| Sensor | Condição | Limite | Ação Automática |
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
│  │  Sensores → Leitura a cada 4s → MQTT Publish            │  │
│  │  MQTT Subscribe → Callback → Controla Atuadores         │  │
│  │  HTTP Server porta 80 → Página Web Embarcada            │  │
│  │  OLED SSD1306 → Exibe dados e alertas                   │  │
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
              ┌──────────────────────────┐
              │        Node-RED          │
              │     localhost:1880       │
              ├──────────────────────────┤
              │  /ui       Dashboard NR  │──► Gauges, Gráficos, Switches
              │  /dashboard  HTML custom │──► Dark mode, Sparklines, Chart.js
              │  /sensores   API JSON    │──► Dados em tempo real
              │  /cmd/:a/:v  Comandos    │──► Controla atuadores via HTTP
              │  Inject 2h               │──► Google Sheets (Apps Script)
              │  Alerta MQTT             │──► E-mail Gmail SMTP
              └──────────────────────────┘
```

---

## 📁 Estrutura do Projeto

```
📦 iot-residencial-esp32/
├── 📄 main.py                     # Código principal do ESP32
├── 📄 ssd1306.py                  # Driver OLED (compatível Wokwi v1.28)
├── 📄 diagram.json                # Esquema de hardware Wokwi
├── 📄 wokwi.toml                  # Configuração do simulador
├── 📄 upload-wokwi.ps1            # Script PowerShell de upload automático
├── 📄 .gitignore                  # Ignora .bin e credenciais
├── 📄 README.md                   # Este arquivo
├── 📁 nodered/
│   ├── 📄 flows_completo.json     # Flow completo do Node-RED
│   └── 📄 dashboard.html          # HTML do dashboard customizado
└── 📁 docs/
    ├── 📄 script_google_sheets.js # Google Apps Script (webhook)
    └── 📄 GUIA_GITHUB.md          # Guia de uso do Git/GitHub
```

> ⚠️ O arquivo `ESP32_GENERIC-20260406-v1.28.0.bin` **não está no repositório** por ser grande demais. Baixe em [micropython.org/download/ESP32_GENERIC](https://micropython.org/download/ESP32_GENERIC/) e coloque na raiz do projeto.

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

Coloque na **raiz do projeto**, junto com o `wokwi.toml`.

### Nodes Node-RED necessários

```powershell
cd %USERPROFILE%\.node-red
npm install node-red-dashboard
npm install node-red-node-email
```

---

## ⚙️ Instalação e Configuração

### 1. Clonar o repositório

```bash
git clone https://github.com/FernandoTakagi-code/iot-residencial-esp32
cd iot-residencial-esp32
```

### 2. Baixar o firmware MicroPython

Coloque o `.bin` na raiz do projeto:

```
iot-residencial-esp32/
├── ESP32_GENERIC-20260406-v1.28.0.bin   ← aqui
├── main.py
├── wokwi.toml
...
```

### 3. Configurar o `main.py`

Abra o `main.py` e altere as variáveis no topo:

```python
WIFI_SSID   = "Wokwi-GUEST"          # No Wokwi: deixe assim
WIFI_PASS   = ""                      # No Wokwi: deixe vazio
MQTT_BROKER = "broker.hivemq.com"
CLIENT_ID   = "esp32_SEU_NOME_aqui"  # ⚠️ MUDE para algo único!
```

> **Por que o CLIENT_ID precisa ser único?**
> O HiveMQ desconecta automaticamente dois clientes com o mesmo ID.
> Use algo como `esp32_fernando_casa` ou `esp32_maria_iot`.

### 4. Configurar o Node-RED

```powershell
# Inicie o Node-RED
node-red

# Acesse no browser
# http://localhost:1880
```

Importe o fluxo:
```
Menu ☰ → Import → cole o conteúdo de nodered/flows_completo.json → Import → Deploy
```

Após o Deploy, clique no botão azul do nó **"Carrega HTML (inicializa)"** para carregar o dashboard customizado na memória.

### 5. Configurar Google Sheets

```
1. Acesse script.google.com → Novo projeto
2. Cole o conteúdo de docs/script_google_sheets.js
3. Execute configurarPlanilha() (primeira vez — clique em ▶️ Executar)
4. Implantar → Novo deployment → App da Web
   - Execute como: Eu mesmo
   - Acesso: Qualquer pessoa
5. Copie a URL gerada (https://script.google.com/macros/s/.../exec)
6. No Node-RED, abra o nó "Prepara Google Sheets"
7. Cole a URL na variável URL_SCRIPT dentro do código
```

### 6. Configurar E-mail (Gmail)

No Node-RED, abra o nó **email** e configure:

```
Server:   smtp.gmail.com
Port:     465
Secure:   ✅ (TLS)
Userid:   seu.email@gmail.com
Password: [Senha de App do Gmail]
```

No nó **"Prepara Email"**, troque o destinatário:
```javascript
msg.to = 'email_do_proprietario@gmail.com';
```

**Criar Senha de App no Gmail:**
1. Acesse [myaccount.google.com/security](https://myaccount.google.com/security)
2. Ative **Verificação em duas etapas**
3. Pesquise **"Senhas de app"**
4. Crie → nomeie "Node-RED" → copie a senha de 16 dígitos

---

## 🚀 Como Rodar

### Passo 1 — Inicie o Node-RED

```powershell
node-red
```

### Passo 2 — Abra o simulador Wokwi

```
VS Code → abra diagram.json → clique em ▶️ Play
```

### Passo 3 — Envie o código ao ESP32 simulado

```powershell
.\upload-wokwi.ps1 -Run
```

O script aguarda o simulador ficar pronto, envia `main.py` e `ssd1306.py` automaticamente e reinicia o ESP32. O OLED deve exibir **"SISTEMA DOMOTICA"** e depois **"WiFi OK!"**.

### Passo 4 — Acesse os dashboards

| URL | Descrição |
|---|---|
| `http://localhost:1880/dashboard` | ✨ Dashboard HTML customizado (dark mode) |
| `http://localhost:1880/ui` | Dashboard padrão Node-RED |
| `http://localhost:8180` | Página web embarcada no ESP32 |

---

## 📡 Tópicos MQTT

### ESP32 → Node-RED (Publish)

| Tópico | Payload | Descrição |
|---|---|---|
| `casa/sensor/temperatura` | `27.5` | Temperatura em °C |
| `casa/sensor/umidade` | `65.0` | Umidade relativa em % |
| `casa/sensor/luminosidade` | `1523` | Luminosidade ADC 0–4095 |
| `casa/sensor/gas` | `312` | Gás/fumaça ADC 0–4095 |
| `casa/sensor/movimento` | `0` ou `1` | PIR: 0=inativo, 1=detectado |
| `casa/status/atuadores` | JSON | Estado atual dos atuadores |
| `casa/alerta` | texto | Mensagem de alerta |

### Node-RED → ESP32 (Subscribe)

| Tópico | Payload | Efeito |
|---|---|---|
| `casa/cmd/led_sala` | `1` ou `0` | Liga/desliga LED da sala |
| `casa/cmd/led_quarto` | `1` ou `0` | Liga/desliga LED do quarto |
| `casa/cmd/buzzer` | `1` ou `0` | Liga/desliga alarme |
| `casa/cmd/janela` | `0` a `180` | Define ângulo do servo motor |

---

## 🌐 Endpoints HTTP

### Node-RED

| Método | URL | Descrição |
|---|---|---|
| GET | `localhost:1880/dashboard` | Dashboard HTML customizado |
| GET | `localhost:1880/ui` | Dashboard padrão Node-RED |
| GET | `localhost:1880/sensores` | JSON com dados dos sensores em tempo real |
| GET | `localhost:1880/cmd/led_sala/1` | Liga LED da sala |
| GET | `localhost:1880/cmd/led_sala/0` | Desliga LED da sala |
| GET | `localhost:1880/cmd/janela/90` | Abre janela 90° |

### ESP32 (via Wokwi redirecionamento)

| Método | URL | Descrição |
|---|---|---|
| GET | `localhost:8180/` | Página web de controle |
| GET | `localhost:8180/?d=led_sala&v=1` | Liga LED da sala |
| GET | `localhost:8180/?d=servo&v=90` | Define servo para 90° |

---

## 📊 Dashboards

### Dashboard HTML Customizado (`/dashboard`)

Interface dark mode desenvolvida com HTML/CSS/JS puro:

| Componente | Descrição |
|---|---|
| Cards de sensores | Temperatura, Umidade, Luminosidade, Gás, PIR com badges de status |
| Sparklines | Mini gráficos de histórico em cada card de sensor |
| Gráfico principal | Chart.js com histórico de Temperatura e Gás |
| Toggles de atuadores | LED Sala, LED Quarto, Buzzer com animação |
| Slider de ângulo | Controle do servo da janela (0°–180°) |
| Banner de alerta | Alerta visual em vermelho quando limites são ultrapassados |
| Atualização automática | Poll a cada 3 segundos via endpoint `/sensores` |

### Dashboard Node-RED (`/ui`)

| Elemento | Tipo | Descrição |
|---|---|---|
| Temperatura | Gauge + Gráfico | 0–60°C, cores por zona |
| Umidade | Gauge | 0–100% |
| Luminosidade | Gauge | ADC 0–4095 |
| Gás/Fumaça | Gauge + Gráfico | ADC 0–4095, vermelho > 2800 |
| Movimento PIR | Texto | "Detectado!" ou "Nenhum" |
| Último Alerta | Texto | Mensagem do alerta mais recente |
| LED Sala | Switch | Liga/desliga remotamente |
| LED Quarto | Switch | Liga/desliga remotamente |
| Buzzer | Switch | Liga/desliga remotamente |
| Janela (Servo) | Switch + Slider | Abre/fecha ou define ângulo |

---

## 📊 Google Sheets

Dados registrados automaticamente a cada 2 horas via webhook Google Apps Script.

### Aba "Sensores"

| Data/Hora | Temperatura | Umidade | Luminosidade | Gás | Alertas no Período |
|---|---|---|---|---|---|
| 25/05/2026 10:00 | 27.5 | 65 | 1200 | 320 | Nenhum |
| 25/05/2026 12:00 | 28.1 | 63 | 1450 | 310 | TEMP ALTA: 46.2C |

### Aba "Alertas"

| Data/Hora | Tipo | Valor | Limite | Ação |
|---|---|---|---|---|
| 25/05/2026 11:23 | Alta Temperatura | 46.2°C | 45°C | E-mail enviado |
| 25/05/2026 14:07 | Gás Detectado | 2950 ADC | 2800 ADC | Buzzer + E-mail |

---

## 📧 Alertas por E-mail

O proprietário recebe um e-mail automático sempre que:

- 🔴 Temperatura ultrapassa **45°C**
- 💨 Nível de gás ultrapassa **ADC 2800** (buzzer também ativa automaticamente)
- 👁️ **Movimento** é detectado pelo PIR

O e-mail inclui: tipo do alerta, valor lido, data/hora e link para o dashboard.

---

## 🎬 Demonstração

> 📹 Vídeo demonstrativo: [link do vídeo aqui]

### Roteiro do Vídeo

| Tempo | Conteúdo |
|---|---|
| 0:00 | Apresentação do projeto e objetivos |
| 0:30 | Estrutura de pastas no VS Code |
| 1:00 | Abrir `diagram.json`, clicar ▶️ Play |
| 1:30 | Executar `.\upload-wokwi.ps1 -Run` no PowerShell |
| 2:00 | OLED acendendo, terminal mostrando leituras |
| 2:30 | Abrir `localhost:8180` — página web do ESP32, ligar LED |
| 3:00 | Abrir `localhost:1880/dashboard` — gauges e sparklines |
| 3:30 | Acionar switch no Node-RED → LED acende no Wokwi |
| 4:00 | Mover slider da janela → servo gira |
| 4:30 | Clicar "A cada 2 horas" → Google Sheets preenchendo |
| 5:00 | Mostrar e-mail de alerta chegando |
| 5:30 | Conclusão e explicação da lógica |

### Screenshots

| Wokwi Simulando | Dashboard /dashboard | Dashboard /ui | Página Web ESP32 |
|---|---|---|---|
| *(print do simulador)* | *(print dark mode)* | *(print Node-RED)* | *(print página web)* |

---

## 🛠️ Tecnologias Utilizadas

| Tecnologia | Versão | Uso |
|---|---|---|
| MicroPython | v1.28 | Programação do ESP32 |
| Wokwi for VS Code | — | Simulação do hardware ESP32 |
| MQTT | 3.1.1 | Protocolo de comunicação IoT |
| HiveMQ | Public Broker | Broker MQTT gratuito |
| Node-RED | 3.x | Automação e fluxos de dados |
| node-red-dashboard | 3.x | Dashboard padrão `/ui` |
| node-red-node-email | — | Envio de alertas por e-mail |
| Chart.js | 4.4.1 | Gráficos do dashboard HTML |
| Google Apps Script | — | Webhook para Google Sheets |
| Google Sheets | — | Armazenamento de dados |
| Gmail SMTP | — | Notificações por e-mail |
| PowerShell | 5+ | Script de upload automático |

---

## 👤 Autores

**Fernando Andrade**
- GitHub: https://github.com/FernandoTakagi-code
- E-mail: fernando.takagi73@gmail.com

---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## 🙏 Agradecimentos

- [Wokwi](https://wokwi.com) — simulador ESP32 para VS Code
- [HiveMQ](https://hivemq.com) — broker MQTT público gratuito
- [MicroPython](https://micropython.org) — Python para microcontroladores
- [Node-RED](https://nodered.org) — plataforma de automação visual
- [Chart.js](https://chartjs.org) — biblioteca de gráficos

---

<div align="center">
  <sub>Projeto desenvolvido para a disciplina de IoT — 2026</sub>
</div>