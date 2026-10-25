# Windows PowerShell 5.1 / PowerShell 7; Python 3.11+.
$ErrorActionPreference = 'Stop'
try {
    $installer = Join-Path $PSScriptRoot 'tools/install_toolbox_agy.py'
    if (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3 $installer @args
    } elseif (Get-Command python -ErrorAction SilentlyContinue) {
        & python $installer @args
    } else {
        throw 'Wymagany Python 3.11+ (py -3 lub python).'
    }
    exit $LASTEXITCODE
} catch {
    [Console]::Error.WriteLine("Blad: $($_.Exception.Message)")
    exit 1
}
