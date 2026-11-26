$ErrorActionPreference = 'Stop'

# Works from a local file or piped from the repo:
#   irm https://raw.githubusercontent.com/toprakpt1/mixamo-mcp/main/install.ps1 | iex
if ($PSScriptRoot -and (Test-Path (Join-Path $PSScriptRoot 'requirements.txt'))) {
    $RepoDir = $PSScriptRoot
} else {
    $RepoDir = if ($env:MIXAMO_MCP_DIR) { $env:MIXAMO_MCP_DIR } else { Join-Path $env:USERPROFILE 'mixamo-mcp' }
    if (Test-Path (Join-Path $RepoDir '.git')) {
        Write-Host "==> Updating existing checkout: $RepoDir"
        git -C $RepoDir pull --ff-only
    } else {
        Write-Host "==> Cloning repository into $RepoDir"
        git clone https://github.com/toprakpt1/mixamo-mcp.git $RepoDir
    }
}

Set-Location $RepoDir

$VenvDir = Join-Path $RepoDir '.venv'
$Python = Join-Path $VenvDir 'Scripts\python.exe'

if (Test-Path $Python) {
    Write-Host "==> Reusing existing virtualenv: $VenvDir"
} else {
    Write-Host "==> Creating virtualenv with Python 3.11"
    if (Get-Command py -ErrorAction SilentlyContinue) {
        py -3.11 -m venv $VenvDir
    } else {
        python -m venv $VenvDir
    }
}

Write-Host "==> Installing Python dependencies"
& $Python -m pip install --upgrade pip
& $Python -m pip install -r requirements.txt

Write-Host "==> Installing Chromium for Playwright"
& $Python -m playwright install chromium

Write-Host ''
Write-Host 'Done. Log in once with:'
Write-Host "  & '$Python' '$RepoDir\login.py'"
