# Ejecuta la suite de pruebas contra el motor recién compilado, en una carpeta temporal.
# Uso: powershell -ExecutionPolicy Bypass -File verificar_motor_nuevo.ps1
$ErrorActionPreference = "Continue"
$root = "D:\codice_lenguaje"
$motor = Join-Path $root "motor_nativo\target\release\codice-motor.exe"
if (-not (Test-Path $motor)) { Write-Output "Sin motor en $motor"; exit 1 }

$tmp = Join-Path $env:TEMP ("codice-rust-suite-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $tmp | Out-Null
$testsDir = Join-Path $tmp "pruebas"; New-Item -ItemType Directory -Path $testsDir | Out-Null
$libDir = Join-Path $tmp "librerias"; New-Item -ItemType Directory -Path $libDir | Out-Null
$ejDir = Join-Path $tmp "ejemplos"; New-Item -ItemType Directory -Path $ejDir | Out-Null

Copy-Item -Path (Join-Path $root "pruebas\*.codice") -Destination $testsDir -Force
Copy-Item -Path (Join-Path $root "librerias\*.codice") -Destination $libDir -Force
Copy-Item -Path (Join-Path $root "ejemplos\*") -Destination $ejDir -Recurse -Force

$tests = Get-ChildItem -LiteralPath $testsDir -Filter *.codice -File | Sort-Object Name
$results = New-Object 'System.Collections.Generic.List[object]'
foreach ($test in $tests) {
    $stdout = Join-Path $tmp ($test.BaseName + ".out")
    $stderr = Join-Path $tmp ($test.BaseName + ".err")
    try {
        $p = Start-Process -FilePath $motor -ArgumentList ('"{0}"' -f $test.FullName) `
             -WorkingDirectory $tmp -RedirectStandardOutput $stdout -RedirectStandardError $stderr `
             -PassThru -WindowStyle Hidden
        if (-not $p.WaitForExit(8000)) {
            Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
            $p.WaitForExit()
            $results.Add([pscustomobject]@{ Name = $test.Name; Status = "TIMEOUT"; Detail = "Excedió 8 segundos" })
        } elseif ($p.ExitCode -eq 0) {
            $results.Add([pscustomobject]@{ Name = $test.Name; Status = "OK"; Detail = "" })
        } else {
            $err = ""
            if (Test-Path $stderr) { $err = Get-Content -Raw $stderr }
            if ([string]::IsNullOrWhiteSpace($err) -and (Test-Path $stdout)) { $err = Get-Content -Raw $stdout }
            $err = ($err -replace '\s+', ' ').Trim()
            if ($err.Length -gt 220) { $err = $err.Substring(0, 220) }
            $results.Add([pscustomobject]@{ Name = $test.Name; Status = "FAIL"; Detail = $err })
        }
    } catch {
        $results.Add([pscustomobject]@{ Name = $test.Name; Status = "ERROR"; Detail = $_.Exception.Message })
    }
}

$ok = @($results | Where-Object Status -eq "OK").Count
$fallos = $results.Count - $ok
Write-Output ("Pruebas: {0}; OK: {1}; Fallos: {2}" -f $tests.Count, $ok, $fallos)
Write-Output ""
foreach ($r in ($results | Where-Object Status -ne "OK" | Sort-Object Status, Name)) {
    Write-Output ("{0,-8} {1} :: {2}" -f $r.Status, $r.Name, $r.Detail)
}