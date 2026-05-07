<#
.SYNOPSIS
    Package contents of model directory with 7-Zip, excluding specified items.
.DESCRIPTION
    Compress all files and subfolders inside d:\Desktop\drawRoi\model into model_package.zip,
    excluding .venv, uv.lock, weights, data.
    Requires 7-Zip installed.
#>

# Set working directory
Set-Location -Path "d:\Desktop\drawRoi"

# Define variables
$sourceDir = "model"
$zipFile = "model_package.zip"
# 修复：全部使用英文标点符号
$excludeItems = @(".venv", "uv.lock", "weights", "data", "__pycache__", "tmp")

# Check if source directory exists
if (-not (Test-Path $sourceDir)) {
    Write-Error "Source directory does not exist: $sourceDir"
    exit 1
}

# Find 7z.exe path
$7zPath = $null
$7zPath = (Get-Command "7z.exe" -ErrorAction SilentlyContinue).Source
if (-not $7zPath) {
    $possiblePaths = @(
        "C:\Program Files\7-Zip\7z.exe",
        "C:\Program Files (x86)\7-Zip\7z.exe"
    )
    foreach ($path in $possiblePaths) {
        if (Test-Path $path) {
            $7zPath = $path
            break
        }
    }
}

if (-not $7zPath) {
    Write-Error "7z.exe not found. Please install 7-Zip or add it to PATH."
    exit 1
}

# Remove existing zip file if present
if (Test-Path $zipFile) {
    Remove-Item $zipFile -Force
    Write-Host "Removed existing zip file: $zipFile"
}

# Build exclude arguments
$excludeArgs = $excludeItems | ForEach-Object { "-x!$_" }

# Execute compression (contents of sourceDir, not the folder itself)
Write-Host "Compressing contents of $sourceDir to $zipFile, excluding: $($excludeItems -join ', ')"
& $7zPath a -tzip $zipFile "$sourceDir\*" $excludeArgs -r -y

# Check result
if ($LASTEXITCODE -eq 0) {
    Write-Host "Compression completed! Zip file created: $zipFile"
} else {
    Write-Error "Compression failed with exit code: $LASTEXITCODE"
}