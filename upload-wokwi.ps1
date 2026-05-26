param(
    [int]$Port = 4001,
    [switch]$Run
)

$ErrorActionPreference = "Stop"

try {
    Write-Host "Enviando arquivos para o MicroPython no Wokwi (porta $Port)..."
    $Args = @("upload_wokwi_repl.py", "--port", "$Port")
    if ($Run) {
        $Args += "--run"
    }
    & python @Args

    if ($LASTEXITCODE -ne 0) {
        throw "upload terminou com codigo $LASTEXITCODE"
    }

    Write-Host "Arquivos enviados."
    if (-not $Run) {
        Write-Host "Agora pare e inicie o simulador no Wokwi para executar o main.py."
    }
    Write-Host "Depois acesse http://localhost:8180"
}
catch {
    Write-Host ""
    Write-Host "Nao consegui enviar os arquivos pelo REPL do MicroPython." -ForegroundColor Yellow
    Write-Host "Confirme que o simulador esta rodando, visivel, e que apareceu >>> no terminal Wokwi."
    Write-Host ".\upload-wokwi.ps1"
    Write-Host ""
    throw
}
