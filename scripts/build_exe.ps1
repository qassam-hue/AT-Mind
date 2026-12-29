<#
.SYNOPSIS
    Builds AT-Mind.exe (one-file desktop app: local FastAPI server + bundled web UI).

.DESCRIPTION
    1) Builds the Next.js static export (frontend/out)             - skipped with -SkipFrontend
    2) Runs PyInstaller with backend/at-mind.spec (one-file, console)
    3) Copies backend/dist/AT-Mind.exe -> dist/AT-Mind.exe and prints its size + SHA256

    NOTE: keep this file ASCII-only so Windows PowerShell 5.1 parses it without a BOM.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\build_exe.ps1
    powershell -ExecutionPolicy Bypass -File scripts\build_exe.ps1 -SkipFrontend
#>
param(
    [switch]$SkipFrontend
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$frontend = Join-Path $root "frontend"
$backend = Join-Path $root "backend"
$venvPy = Join-Path $backend ".venv\Scripts\python.exe"
$builtExe = Join-Path $backend "dist\AT-Mind.exe"
$outDir = Join-Path $root "dist"
$finalExe = Join-Path $outDir "AT-Mind.exe"

if (-not (Test-Path -LiteralPath $venvPy)) {
    throw "Backend venv not found: $venvPy. Create it first: cd backend; python -m venv .venv; .venv\Scripts\pip install -e .[dev] pyinstaller"
}

# 1) PyInstaller must be installed in the backend venv.
& $venvPy -c "import PyInstaller" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing pyinstaller into backend\.venv ..."
    & $venvPy -m pip install --disable-pip-version-check pyinstaller
    if ($LASTEXITCODE -ne 0) { throw "Failed to install pyinstaller." }
}

# 2) Frontend static export.
if (-not $SkipFrontend) {
    Write-Host "Building frontend static export ..."
    Push-Location $frontend
    try {
        $npm = Get-Command npm -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($npm) { & $npm.Source run build } else { & "npm.cmd" run build }
        if ($LASTEXITCODE -ne 0) { throw "Frontend build failed (npm run build)." }
    } finally {
        Pop-Location
    }
}

if (-not (Test-Path -LiteralPath (Join-Path $frontend "out\index.html"))) {
    throw "frontend\out is missing - run: cd frontend; npm run build"
}

# 3) PyInstaller one-file build.
Write-Host "Running PyInstaller ..."
Push-Location $backend
try {
    & $venvPy -m PyInstaller --noconfirm --clean at-mind.spec
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller build failed." }
} finally {
    Pop-Location
}

if (-not (Test-Path -LiteralPath $builtExe)) {
    throw "Build did not produce the expected file: $builtExe"
}

New-Item -ItemType Directory -Force -Path $outDir | Out-Null
Copy-Item -LiteralPath $builtExe -Destination $finalExe -Force

$size = [math]::Round((Get-Item -LiteralPath $finalExe).Length / 1MB, 1)
$hash = (Get-FileHash -LiteralPath $finalExe -Algorithm SHA256).Hash
Write-Host ""
Write-Host "AT-Mind.exe built: $finalExe ($size MB)"
Write-Host "SHA256: $hash"
exit 0
