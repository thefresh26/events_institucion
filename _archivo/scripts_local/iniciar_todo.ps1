<#
  Conexion Escolar - arranca TODO en este computador: API principal (8000), API auxiliar (4000),
  y la IA (Ollama + Open WebUI en 3000). Doble clic en iniciar_todo.bat o:  .\scripts_local\iniciar_todo.ps1
  No guarda claves: usa los .env que ya existen en backend\ y aux_api\.
#>
$raiz = Split-Path -Parent $PSScriptRoot
function Paso($t){ Write-Host "`n=== $t" -ForegroundColor Cyan }
function Ok($t){ Write-Host "  OK  $t" -ForegroundColor Green }
function Aviso($t){ Write-Host "  !!  $t" -ForegroundColor Yellow }

# --- API principal (FastAPI) ---
Paso "API principal (FastAPI) -> http://localhost:8000  (Swagger: /docs)"
$be = Join-Path $raiz "backend"
if (-not (Test-Path "$be\.env")) { Aviso "Falta backend\.env (copia .env.example y completa las variables)"; }
if (-not (Test-Path "$be\venv\Scripts\python.exe")) {
  Aviso "Creando entorno virtual (solo la primera vez)..."
  python -m venv "$be\venv"
  & "$be\venv\Scripts\pip.exe" install -r "$be\requirements.txt"
}
Start-Process powershell -WorkingDirectory $be -ArgumentList "-NoExit","-Command","Write-Host 'API PRINCIPAL' -ForegroundColor Cyan; .\venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000"
Ok "lanzada en otra ventana"

# --- API auxiliar (Express) ---
Paso "API auxiliar (Express + MySQL)"
$ax = Join-Path $raiz "aux_api"
if (-not (Test-Path "$ax\node_modules")) { Aviso "npm install (primera vez)..."; Push-Location $ax; npm install; Pop-Location }
Start-Process powershell -WorkingDirectory $ax -ArgumentList "-NoExit","-Command","Write-Host 'API AUXILIAR' -ForegroundColor Cyan; npm start"
Ok "lanzada en otra ventana"

# --- IA: Ollama + Open WebUI ---
Paso "IA (Ollama + Open WebUI) -> http://localhost:3000"
if (Get-Command ollama -ErrorAction SilentlyContinue) {
  if (-not (Get-Process ollama -ErrorAction SilentlyContinue)) { Start-Process ollama -ArgumentList "serve" -WindowStyle Minimized }
  Ok "Ollama activo (modelos: $((ollama list 2>$null | Select-Object -Skip 1 | ForEach-Object { ($_ -split '\s+')[0] }) -join ', '))"
} else { Aviso "Ollama no esta instalado (ollama.com)" }
if (Get-Command docker -ErrorAction SilentlyContinue) {
  docker info *> $null
  if ($LASTEXITCODE -ne 0) {
    Aviso "Docker Desktop esta apagado: abriendolo (espera ~1 min)..."
    $dd = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    if (Test-Path $dd) { Start-Process $dd }
    for ($i=0; $i -lt 40; $i++) { Start-Sleep 5; docker info *> $null; if ($LASTEXITCODE -eq 0) { break } }
  }
  Push-Location (Join-Path $raiz "ia"); docker compose up -d; Pop-Location
  Ok "Open WebUI iniciado"
} else { Aviso "Docker no esta instalado" }

# --- Comprobar y abrir ---
Paso "Comprobando"
Start-Sleep 8
foreach ($u in @("http://localhost:8000/docs","http://localhost:3000")) {
  try { $r = Invoke-WebRequest $u -UseBasicParsing -TimeoutSec 20; Ok "$u -> $($r.StatusCode)" } catch { Aviso "$u no responde todavia (espera unos segundos y recarga)" }
}
Start-Process "http://localhost:8000"
Start-Process "http://localhost:8000/docs"
Start-Process "http://localhost:3000"
Write-Host "`nListo. Para apagar: cierra las dos ventanas de las APIs y ejecuta 'docker compose stop' en ia\." -ForegroundColor Green
