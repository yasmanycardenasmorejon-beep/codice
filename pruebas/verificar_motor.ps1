# Verifica el motor nativo de Códice contra la suite de pruebas.
# Uso:  powershell -ExecutionPolicy Bypass -File verificar_motor.ps1
# Requiere: motor_nativo/target/release/codice-motor.exe (compilar con cargo build --release)

$ErrorActionPreference = "Continue"
$raiz = Split-Path -Parent $MyInvocation.MyCommand.Path
$motor = Join-Path $raiz "..\motor_nativo\target\release\codice-motor.exe"
if (-not (Test-Path $motor)) {
    Write-Host "No encuentro el motor en $motor" -ForegroundColor Red
    Write-Host "Compila primero: cd motor_nativo; cargo build --release"
    exit 1
}

$archivos = Get-ChildItem (Join-Path $raiz "\*.codice") | Sort-Object Name
$ok = 0
$fallo = @()
foreach ($f in $archivos) {
    $p = Start-Process -FilePath $motor -ArgumentList $f.FullName -WorkingDirectory (Join-Path $raiz "..") `
         -Wait -PassThru -NoNewWindow -RedirectStandardOutput "$env:TEMP\out.txt" -RedirectStandardError "$env:TEMP\err.txt"
    $salida = Get-Content "$env:TEMP\out.txt" -Raw -ErrorAction SilentlyContinue
    if ($p.ExitCode -eq 0) {
        $ok++
        Write-Host ("OK    {0}" -f $f.Name) -ForegroundColor Green
    } else {
        $detalle = (Get-Content "$env:TEMP\err.txt" -Raw -ErrorAction SilentlyContinue)
        if (-not $detalle) { $detalle = $salida }
        $detalle = ($detalle -replace "\r", "") -replace "\s+", " "
        if ($detalle.Length -gt 150) { $detalle = $detalle.Substring(0, 150) }
        $fallo += [pscustomobject]@{ Archivo = $f.Name; Detalle = $detalle }
        Write-Host ("FALLO {0}: {1}" -f $f.Name, $detalle) -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host ("Motor nativo: {0} de {1} pruebas terminan sin error" -f $ok, $archivos.Count) -ForegroundColor Cyan
if ($fallo.Count -gt 0) {
    Write-Host "`nFallos por motivo:" -ForegroundColor Cyan
    $fallo | Group-Object Detalle | Sort-Object Count -Descending | ForEach-Object {
        Write-Host ("  ({0}) {1}" -f $_.Count, $_.Name)
    }
}
