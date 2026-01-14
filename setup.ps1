Write-Host "Starting Automated Lab Setup..." -ForegroundColor Cyan
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
 
# 1. Creating Project Directories
Write-Host "[1/7] Creating lab directories..." -ForegroundColor Yellow
$folders = @("C:\Lab\Samples", "C:\Lab\Logs", "C:\Lab\Tools", "C:\Lab\Captures")
foreach ($folder in $folders) {
    if (!(Test-Path $folder)) { New-Item -Path $folder -ItemType Directory }
}

# 2. Disabling Security
Write-Host "[2/7] Disabling Security..." -ForegroundColor Yellow
Set-MpPreference -DisableRealtimeMonitoring $true -DisableBehaviorMonitoring $true -DisableIOAVProtection $true
netsh advfirewall set allprofiles state off

# 3. Configuring Advanced Auditing 
Write-Host "[3/7] Configuring audit policies..." -ForegroundColor Yellow
auditpol /set /category:"Detailed Tracking" /success:enable
auditpol /set /category:"Object Access" /success:enable /failure:enable

# 4. Installing Sysmon 
Write-Host "[4/7] Installing Sysmon (Telemetry Agent)..." -ForegroundColor Yellow
$sysmonPath = "C:\Lab\Tools\Sysmon.zip"
$sysmonUrl = "https://download.sysinternals.com/files/Sysmon.zip"
if (!(Test-Path "C:\Lab\Tools\Sysmon64.exe")) {
    Invoke-WebRequest -Uri $sysmonUrl -OutFile $sysmonPath
    Expand-Archive -Path $sysmonPath -DestinationPath "C:\Lab\Tools\" -Force
    Start-Process -FilePath "C:\Lab\Tools\Sysmon64.exe" -ArgumentList "-i -n -accepteula" -Wait
}

# 5. Machine Learning Libraries
Write-Host "[5/7] Installing XGBoost, Pandas, Scikit-Learn, and Numpy..." -ForegroundColor Yellow
if (Get-Command python -ErrorAction SilentlyContinue) {
    Write-Host "Python detected. Upgrading pip and installing libraries..." -ForegroundColor Green
    python -m pip install --upgrade pip
    python -m pip install xgboost pandas scikit-learn numpy
} else {
    Write-Host "ERROR: Python not found. Please install Python 3.11 and check 'Add to PATH' before running this script." -ForegroundColor Red
}

# 6. UI Tweaks
Write-Host "[6/7] Showing file extensions..." -ForegroundColor Yellow
Set-ItemProperty -Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced" -Name "HideFileExt" -Value 0
Stop-Process -Name explorer -Force

# 7. Snapshot Reminder
Write-Host "==========================================================" -ForegroundColor Green
Write-Host "SETUP COMPLETE" -ForegroundColor Green
Write-Host "Libraries installed: XGBoost, Pandas, Scikit-Learn, Numpy"
Write-Host "Sysmon (Simson) is now logging to Event Viewer."
Write-Host "==========================================================" -ForegroundColor Green