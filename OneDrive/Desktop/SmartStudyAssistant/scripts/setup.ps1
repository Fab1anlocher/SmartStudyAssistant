# Smart Study Assistant - Setup Script für Windows PowerShell
# Automatische Installation und Konfiguration

Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host "  Smart Study Assistant - Setup" -ForegroundColor Cyan
Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host ""

# 1. Python Version prüfen
Write-Host "[1/6] Prüfe Python Installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ $pythonVersion gefunden" -ForegroundColor Green
} catch {
    Write-Host "✗ Python nicht gefunden!" -ForegroundColor Red
    Write-Host "Bitte installiere Python 3.9+ von https://www.python.org/" -ForegroundColor Red
    exit 1
}

# 2. Virtuelle Umgebung erstellen (optional aber empfohlen)
Write-Host ""
Write-Host "[2/6] Erstelle virtuelle Umgebung (optional)..." -ForegroundColor Yellow
$createVenv = Read-Host "Möchtest du eine virtuelle Umgebung erstellen? (empfohlen) [j/N]"

if ($createVenv -eq 'j' -or $createVenv -eq 'J') {
    if (Test-Path "venv") {
        Write-Host "✓ Virtuelle Umgebung existiert bereits" -ForegroundColor Green
    } else {
        Write-Host "Erstelle virtuelle Umgebung..." -ForegroundColor Gray
        python -m venv venv
        Write-Host "✓ Virtuelle Umgebung erstellt" -ForegroundColor Green
    }
    
    Write-Host "Aktiviere virtuelle Umgebung..." -ForegroundColor Gray
    .\venv\Scripts\Activate.ps1
    Write-Host "✓ Virtuelle Umgebung aktiviert" -ForegroundColor Green
}

# 3. Dependencies installieren
Write-Host ""
Write-Host "[3/6] Installiere Python-Pakete..." -ForegroundColor Yellow
Write-Host "Dies kann einige Minuten dauern..." -ForegroundColor Gray
pip install -r requirements.txt --quiet
Write-Host "✓ Alle Pakete installiert" -ForegroundColor Green

# 4. .env Datei konfigurieren
Write-Host ""
Write-Host "[4/6] Konfiguriere Umgebungsvariablen..." -ForegroundColor Yellow

if (Test-Path ".env") {
    Write-Host "✓ .env Datei existiert bereits" -ForegroundColor Green
} else {
    Copy-Item "config\.env.example" ".env"
    Write-Host "✓ .env Datei erstellt" -ForegroundColor Green
    Write-Host ""
    Write-Host "WICHTIG: Bitte trage deinen OpenAI API Key ein!" -ForegroundColor Red
    Write-Host "1. Öffne die Datei '.env'" -ForegroundColor Yellow
    Write-Host "2. Ersetze 'OPENAI_API_KEY=' mit deinem echten API Key" -ForegroundColor Yellow
    Write-Host "3. Speichere die Datei" -ForegroundColor Yellow
    Write-Host ""
    $openEnv = Read-Host "Möchtest du die .env Datei jetzt öffnen? [j/N]"
    if ($openEnv -eq 'j' -or $openEnv -eq 'J') {
        notepad .env
    }
}

# 5. Streamlit Secrets konfigurieren
Write-Host ""
Write-Host "[5/6] Konfiguriere Streamlit Secrets..." -ForegroundColor Yellow

if (-not (Test-Path ".streamlit")) {
    New-Item -ItemType Directory -Path ".streamlit" | Out-Null
}

if (Test-Path ".streamlit\secrets.toml") {
    Write-Host "✓ Streamlit Secrets bereits konfiguriert" -ForegroundColor Green
} else {
    Copy-Item ".streamlit\secrets.toml.example" ".streamlit\secrets.toml"
    Write-Host "✓ Streamlit Secrets Template erstellt" -ForegroundColor Green
    Write-Host "Du kannst API Keys auch direkt in der App-Sidebar eingeben!" -ForegroundColor Cyan
}

# 6. Test-Start
Write-Host ""
Write-Host "[6/6] Setup abgeschlossen!" -ForegroundColor Green
Write-Host ""
Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host "  ✓ Installation erfolgreich!" -ForegroundColor Green
Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Nächste Schritte:" -ForegroundColor Yellow
Write-Host "1. Trage deinen OpenAI API Key in .env ein" -ForegroundColor White
Write-Host "2. Starte die App mit: python -m streamlit run app.py" -ForegroundColor White
Write-Host "3. Öffne http://localhost:8501 im Browser" -ForegroundColor White
Write-Host ""

$startNow = Read-Host "Möchtest du die App jetzt starten? [j/N]"
if ($startNow -eq 'j' -or $startNow -eq 'J') {
    Write-Host ""
    Write-Host "Starte Smart Study Assistant..." -ForegroundColor Green
    Write-Host "Drücke Strg+C zum Beenden" -ForegroundColor Gray
    Write-Host ""
    python -m streamlit run app.py
}

Write-Host ""
Write-Host "Viel Erfolg mit dem Smart Study Assistant! 🎓📚" -ForegroundColor Cyan
