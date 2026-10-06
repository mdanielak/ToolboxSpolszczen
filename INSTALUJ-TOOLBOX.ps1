# Celowo bez param(): parsujemy $args, aby przyjmować dokładnie --projekt
# także przy uruchomieniu przez powershell/pwsh -File.
$ErrorActionPreference = 'Stop'

function Show-Usage {
 Write-Host 'Użycie: .\INSTALUJ-TOOLBOX.ps1 --projekt "path/to/dir"'
 Write-Host 'Kopiuje toolbox do .opencode w istniejącym katalogu projektu.'
 Write-Host 'Istniejące pliki i katalogi skilli są pomijane w całości.'
}

function Get-ExistingEntry([string]$Path) {
 # Czytaj wpis katalogu, nie cel dowiązania. Get-Item w Windows PowerShell
 # może nie zwrócić wpisu dla dowiązania prowadzącego do brakującego pliku.
 $parent = [System.IO.Path]::GetDirectoryName($Path)
 $name = [System.IO.Path]::GetFileName($Path)
 if ([System.IO.Directory]::Exists($parent)) {
  $directory = [System.IO.DirectoryInfo]$parent
  $directory.GetFileSystemInfos() | Where-Object { $_.Name -eq $name }
 }
}

function Assert-LocalDirectory([string]$Path) {
 $item = Get-ExistingEntry $Path
 if ($null -ne $item) {
  if ($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
   throw "Katalog docelowy jest dowiązaniem lub junction: $Path"
  }
  if ($item -isnot [System.IO.DirectoryInfo]) {
   throw "Ścieżka docelowa nie jest katalogiem: $Path"
  }
 }
}

try {
 if ($args.Count -eq 1 -and ($args[0] -ceq '--help' -or $args[0] -ceq '-h')) {
  Show-Usage
  exit 0
 }
 if ($args.Count -ne 2) {
  Show-Usage
  throw 'Wymagany jest dokładnie jeden argument --projekt ze ścieżką.'
 }
 if ($args[0] -cne '--projekt') {
  throw "Nieznany argument: $($args[0]). Użyj --projekt lub --help."
 }
 if ([string]::IsNullOrEmpty($args[1])) {
  throw 'Ścieżka projektu nie może być pusta.'
 }

 # Get-Item rozwiązuje ścieżkę względem katalogu wywołania i nie rozwija globów.
 $project = Get-Item -LiteralPath $args[1] -Force
 if (-not $project.PSIsContainer -or $project.PSProvider.Name -ne 'FileSystem') {
  throw "Ścieżka projektu nie jest katalogiem systemu plików: $($args[1])"
 }
 $dst = Join-Path $project.FullName '.opencode'
 $sections = @('agents', 'commands', 'skills')

 # Walidacja całej paczki i katalogów docelowych przed pierwszym zapisem.
 Assert-LocalDirectory $dst
 foreach ($section in $sections) {
  Assert-LocalDirectory (Join-Path $dst $section)
  $source = Join-Path $PSScriptRoot ".opencode/$section"
  if (-not (Test-Path -LiteralPath $source -PathType Container)) {
   throw "Brak sekcji w paczce: $section"
  }
 }

 $copied = 0
 $skipped = 0
 foreach ($section in $sections) {
  $dest = Join-Path $dst $section
  # CreateDirectory traktuje nawiasy [] dosłownie, również w Windows PowerShell.
  [System.IO.Directory]::CreateDirectory($dest) | Out-Null
  foreach ($item in Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot ".opencode/$section")) {
   $target = Join-Path $dest $item.Name
   $existing = Get-ExistingEntry $target
   if ($null -ne $existing) {
    Write-Host "Pomijam istniejący: $target"
    $skipped++
   } else {
    Copy-Item -LiteralPath $item.FullName -Destination $target -Recurse
    $copied++
   }
  }
 }
 Write-Host "Gotowe. Toolbox projektu: $dst"
 Write-Host "Skopiowano elementów: $copied; pominięto: $skipped."
 Write-Host "Uruchom opencode w katalogu: $($project.FullName)"
 Write-Host 'Następnie wpisz /spolszcz. Konfiguracja globalna nie została zmieniona.'
} catch {
 [Console]::Error.WriteLine("Błąd: $($_.Exception.Message)")
 exit 1
}
