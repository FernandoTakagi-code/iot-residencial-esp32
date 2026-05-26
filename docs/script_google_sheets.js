// =============================================================================
// Google Apps Script - Webhook para Google Sheets
// Sistema IoT Residencial - ESP32
// =============================================================================
// INSTRUÇÕES DE INSTALAÇÃO:
// 1. Acesse script.google.com
// 2. Crie um novo projeto e cole este código
// 3. Clique em "Implantar" > "Novo Deployment" > "App da Web"
// 4. Execute como: "Eu mesmo"  |  Acesso: "Qualquer pessoa"
// 5. Copie a URL gerada e cole no nó "http_google_sheets" do Node-RED
// =============================================================================

const SHEET_NAME_SENSORES = "Sensores";
const SHEET_NAME_ALERTAS  = "Alertas";

// ─── RECEBE POST do Node-RED ───────────────────────────────────────────────────
function doPost(e) {
  try {
    const dados = JSON.parse(e.postData.contents);
    const ss    = SpreadsheetApp.getActiveSpreadsheet();

    // Decide qual aba gravar com base no tipo de dado
    if (dados.tipo === "alerta") {
      gravarAlerta(ss, dados);
    } else {
      gravarSensores(ss, dados);
    }

    return ContentService
      .createTextOutput(JSON.stringify({ status: "OK", timestamp: new Date().toISOString() }))
      .setMimeType(ContentService.MimeType.JSON);

  } catch (err) {
    return ContentService
      .createTextOutput(JSON.stringify({ status: "ERRO", erro: err.message }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}

// ─── RECEBE GET (teste) ────────────────────────────────────────────────────────
function doGet(e) {
  return ContentService
    .createTextOutput("Sistema IoT - Google Sheets Webhook ativo!")
    .setMimeType(ContentService.MimeType.TEXT);
}

// ─── GRAVA LEITURA DE SENSORES ─────────────────────────────────────────────────
function gravarSensores(ss, dados) {
  let aba = ss.getSheetByName(SHEET_NAME_SENSORES);

  // Cria aba se não existir
  if (!aba) {
    aba = ss.insertSheet(SHEET_NAME_SENSORES);
    // Cabeçalho
    aba.appendRow([
      "Data/Hora",
      "Temperatura (°C)",
      "Umidade (%)",
      "Luminosidade (ADC)",
      "Gás/Fumaça (ADC)",
      "Alertas no Período"
    ]);
    // Formata cabeçalho
    const header = aba.getRange(1, 1, 1, 6);
    header.setBackground("#1e3a5f");
    header.setFontColor("#ffffff");
    header.setFontWeight("bold");
    header.setHorizontalAlignment("center");
    aba.setFrozenRows(1);
    aba.setColumnWidth(1, 160);
    aba.setColumnWidth(2, 140);
    aba.setColumnWidth(3, 120);
    aba.setColumnWidth(4, 150);
    aba.setColumnWidth(5, 150);
    aba.setColumnWidth(6, 250);
  }

  // Insere linha de dados
  const linha = [
    dados.timestamp    || new Date().toLocaleString("pt-BR"),
    dados.temperatura  || "N/A",
    dados.umidade      || "N/A",
    dados.luminosidade || "N/A",
    dados.gas          || "N/A",
    dados.alertas      || "Nenhum"
  ];
  aba.appendRow(linha);

  // Aplica formatação condicional na temperatura
  const ultimaLinha = aba.getLastRow();
  const celTemp = aba.getRange(ultimaLinha, 2);
  const temp = parseFloat(dados.temperatura);
  if (!isNaN(temp)) {
    if (temp >= 35)       celTemp.setBackground("#ffcccc");  // Vermelho claro = alta
    else if (temp <= 10)  celTemp.setBackground("#cce5ff");  // Azul claro = baixa
    else                  celTemp.setBackground("#ccffcc");  // Verde claro = normal
  }

  // Formata célula de alertas em laranja se houver alertas
  if (dados.alertas && dados.alertas !== "Nenhum") {
    aba.getRange(ultimaLinha, 6).setBackground("#fff3cd").setFontColor("#856404");
  }

  // Limita a 1000 linhas (remove as mais antigas)
  if (ultimaLinha > 1001) {
    aba.deleteRow(2);
  }
}

// ─── GRAVA ALERTA ESPECÍFICO ───────────────────────────────────────────────────
function gravarAlerta(ss, dados) {
  let aba = ss.getSheetByName(SHEET_NAME_ALERTAS);

  if (!aba) {
    aba = ss.insertSheet(SHEET_NAME_ALERTAS);
    aba.appendRow(["Data/Hora", "Tipo de Alerta", "Valor Lido", "Limite", "Ação Tomada"]);
    const header = aba.getRange(1, 1, 1, 5);
    header.setBackground("#7f1d1d");
    header.setFontColor("#ffffff");
    header.setFontWeight("bold");
    header.setHorizontalAlignment("center");
    aba.setFrozenRows(1);
    aba.setColumnWidth(1, 160);
    aba.setColumnWidth(2, 200);
    aba.setColumnWidth(3, 120);
    aba.setColumnWidth(4, 120);
    aba.setColumnWidth(5, 200);
  }

  aba.appendRow([
    dados.timestamp  || new Date().toLocaleString("pt-BR"),
    dados.tipo_alerta|| "ALERTA",
    dados.valor      || "N/A",
    dados.limite     || "N/A",
    dados.acao       || "Notificação enviada"
  ]);

  // Colore a linha de alerta em vermelho claro
  const ultimaLinha = aba.getLastRow();
  aba.getRange(ultimaLinha, 1, 1, 5).setBackground("#ffcccc");
}

// ─── FUNÇÃO DE CONFIGURAÇÃO INICIAL (rodar uma vez manualmente) ───────────────
function configurarPlanilha() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  ss.rename("IoT Residencial - Dados dos Sensores");

  // Remove aba padrão se existir
  const abaPadrao = ss.getSheetByName("Plan1") || ss.getSheetByName("Sheet1");
  if (abaPadrao && ss.getSheets().length > 1) {
    ss.deleteSheet(abaPadrao);
  }

  // Cria as abas
  gravarSensores(ss, {
    timestamp: "EXEMPLO",
    temperatura: "25.5",
    umidade: "60",
    luminosidade: "1500",
    gas: "300",
    alertas: "Nenhum"
  });

  gravarAlerta(ss, {
    timestamp: "EXEMPLO",
    tipo_alerta: "Teste de configuração",
    valor: "0",
    limite: "0",
    acao: "Sistema configurado com sucesso"
  });

  SpreadsheetApp.getUi().alert(
    "✅ Planilha configurada!\n\n" +
    "Abas criadas: Sensores | Alertas\n" +
    "Agora implante como App da Web e copie a URL para o Node-RED."
  );
}