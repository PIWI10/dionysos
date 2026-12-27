# Installe Dionysos, puis lui propose une fausse version plus récente (update-feed.mjs) avec la mise
# à jour automatique allumée : l'appli doit télécharger l'installeur, le lancer et se rouvrir toute seule.
# Avant cela, la 2026.12.1, qui s'appelait « Dionysos Glass », doit passer toute seule à cette version.
#   update-windows.ps1 <installeur.exe> <le même, sous l'ancien nom>
param([Parameter(Mandatory)][string]$Setup, [Parameter(Mandatory)][string]$Former)
$ErrorActionPreference = 'Stop'
$exe = Join-Path $env:LOCALAPPDATA 'Dionysos\dionysos.exe'
$data = Join-Path $env:APPDATA 'dionysos-glass'
$appLog = Join-Path $data 'logs\latest.log'

function Read-Log { if (Test-Path $appLog) { Get-Content $appLog -Raw -Encoding utf8 } else { '' } }
function Wait-For([string]$What, [int]$Seconds, [scriptblock]$Test) {
  for ($i = 0; $i -lt $Seconds; $i += 3) { if (& $Test) { "✓ $What"; return }; Start-Sleep 3 }
  Add-Type -AssemblyName System.Windows.Forms, System.Drawing
  $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  [System.Drawing.Graphics]::FromImage($bmp).CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
  $bmp.Save("$PWD\failure.png")
  Read-Log
  Get-Content feed.log -ErrorAction SilentlyContinue
  throw "timeout: $What"
}

# --- De l'ancien nom au nouveau
$oldDir = Join-Path $env:LOCALAPPDATA 'Dionysos Glass'
Invoke-WebRequest https://github.com/PIWI10/dionysos/releases/download/glass-2026.12.1/dionysos-glass-windows-x64-setup.exe -OutFile former.exe -UseBasicParsing
Start-Process ./former.exe '/S' -Wait
if (-not (Test-Path "$oldDir\dionysos-glass.exe")) { throw 'the former version did not install' }
New-Item -ItemType Directory -Force $data | Out-Null
[System.IO.File]::WriteAllText((Join-Path $data 'config.json'), '{"autoupdate":true}')
$feed = Start-Process node ".github/smoke/update-feed.mjs $Former" -RedirectStandardOutput feed.log -RedirectStandardError feed-errors.log -NoNewWindow -PassThru
Start-Sleep 2
$env:DIONYSOS_UPDATE_FEED = 'http://127.0.0.1:8099/latest'
Start-Process "$oldDir\dionysos-glass.exe"
Wait-For 'the former version downloaded this one' 240 { (Get-Content feed.log -Raw) -match '/dionysos-glass-windows-x64-setup\.exe' }
Wait-For 'reopened under the new name' 150 { Get-Process dionysos -ErrorAction SilentlyContinue }
if (Test-Path $oldDir) { Get-ChildItem $oldDir -Recurse; throw 'the former version is still there' }
if (Test-Path "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Dionysos Glass.lnk") { throw 'the former shortcut is still there' }
"✓ Dionysos Glass became Dionysos"
Remove-Item Env:DIONYSOS_UPDATE_FEED
Get-Process dionysos, msedgewebview2 -ErrorAction SilentlyContinue | Stop-Process -Force
if (-not $feed.HasExited) { Stop-Process $feed -Force }
Start-Sleep 3
Remove-Item -Recurse -Force $data

# --- Installation, premier lancement, mise à jour
Start-Process $Setup '/S' -Wait
if (-not (Test-Path $exe)) { throw "not installed: $exe" }

# Premier lancement : l'appli écrit ses réglages et cherche une mise à jour sur GitHub.
$answered = 'est à jour|Mise à jour disponible|status client error \((403|429)'
$first = Start-Process $exe -PassThru
for ($i = 0; $i -lt 90 -and (Read-Log) -notmatch $answered; $i += 3) { Start-Sleep 3 }
if ((Read-Log) -notmatch $answered) {
  # Réseau d'une machine neuve, ou Discord qui répond 502 (1 fois sur 48 mesurées) : un second essai, signalé.
  Write-Host '::warning::Discord did not load on the first start, trying once more'
  Get-Process dionysos, msedgewebview2 -ErrorAction SilentlyContinue | Stop-Process -Force
  Start-Sleep 3
  $first = Start-Process $exe -PassThru
}
Wait-For 'first start, update check answered' 240 { (Read-Log) -match $answered }
Copy-Item $appLog first-start.log
Get-Process dionysos | Stop-Process -Force
Start-Sleep 5

$config = Join-Path $data 'config.json'
$json = Get-Content $config -Raw | ConvertFrom-Json
$json | Add-Member autoupdate $true -Force
[System.IO.File]::WriteAllText($config, ($json | ConvertTo-Json -Depth 20))

Start-Process node ".github/smoke/update-feed.mjs $Setup" -RedirectStandardOutput feed.log -RedirectStandardError feed-errors.log -NoNewWindow
Start-Sleep 2
$env:DIONYSOS_UPDATE_FEED = 'http://127.0.0.1:8099/latest'
$old = Start-Process $exe -PassThru
Wait-For 'package downloaded' 240 { (Get-Content feed.log -Raw) -match '/dionysos-windows-x64-setup\.exe' }
Wait-For 'old instance closed' 60 { $old.HasExited }
Wait-For 'reopened by the installer' 120 { Get-Process dionysos -ErrorAction SilentlyContinue | Where-Object { $_.Id -ne $old.Id } }
Wait-For 'the reopened app runs' 240 { (Read-Log) -match 'est à jour|status client error \((403|429)' }
Copy-Item $appLog after-update.log
"✓ Dionysos updated itself on Windows"
