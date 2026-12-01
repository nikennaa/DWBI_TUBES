# Jalankan ETL: powershell -File etl\run_etl.ps1 [-EnvFile .env.local]
# Kredensial DB dikirim lewat kettle.properties sementara (KETTLE_HOME), bukan argumen -param (tanda = dipecah oleh .bat).
param([string]$EnvFile = "$PSScriptRoot\..\.env", [string]$Level = "Basic")
$cfg = @{}
Get-Content $EnvFile | Where-Object { $_ -match '^\s*[^#].*=' } | ForEach-Object { $k, $v = $_ -split '=', 2; $cfg[$k.Trim()] = $v.Trim() }
$etl = (Resolve-Path $PSScriptRoot).Path
$data = (Resolve-Path "$PSScriptRoot\..\data").Path
$kh = Join-Path $env:TEMP "kettle_home_dwbi"
New-Item -ItemType Directory -Force "$kh\.kettle" | Out-Null
$props = @("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD", "DB_SSLMODE") | ForEach-Object { "$_=$($cfg[$_])" }
$props += "ETL_DIR=$($etl -replace '\\','/')"
$props += "DATA_DIR=$($data -replace '\\','/')"
Set-Content -Path "$kh\.kettle\kettle.properties" -Value $props -Encoding ascii
$env:KETTLE_HOME = $kh
$env:Path = "C:\Users\Sena\Pentaho\data-integration;" + $env:Path
Push-Location "C:\Users\Sena\Pentaho\data-integration"
[Environment]::CurrentDirectory = (Get-Location).Path
& .\Kitchen.bat "/file:$($etl -replace '\\','/')/job_etl_hotel_dw.kjb" "/level:$Level"
Pop-Location
Remove-Item -Recurse -Force $kh
