# PowerShell script to run the program
Write-Host "Current directory: $pwd"
Write-Host

# List current files to verify
Write-Host "Files in current directory:"
get-childitem | select name
Write-Host

# Check if files exist using relative path
if (Test-Path ".\simple_extract.py") {
    Write-Host "Found simple_extract.py"
} else {
    Write-Host "Error: simple_extract.py not found in current directory"
    pause
    exit 1
}

# Try to run using py.exe (Windows Python launcher) first
Write-Host "Trying to run with Windows Python launcher (py.exe)..."
& py .\simple_extract.py

if ($LASTEXITCODE -ne 0) {
    Write-Host "\npy.exe failed, trying python.exe..."
    # Fall back to python.exe
    & python .\simple_extract.py
}

Write-Host "\nProgram exited with code: $LASTEXITCODE"
pause