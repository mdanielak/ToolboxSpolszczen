# Windows PowerShell 5.1 / PowerShell 7; Python 3.11+.
$ErrorActionPreference = 'Stop'
try {
    $installer = Join-Path $PSScriptRoot 'tools/install_toolbox_all.py'
    if (Get-Command python -ErrorAction SilentlyContinue) {
        & python $installer --wszystkie-gry @args
    } elseif (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3 $installer --wszystkie-gry @args
    } else {
        throw 'Wymagany Python 3.11+ (python lub py -3).'
    }
    exit $LASTEXITCODE
} catch {
    [Console]::Error.WriteLine("Blad: $($_.Exception.Message)")
    exit 1
}
