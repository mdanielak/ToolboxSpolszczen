# Bez param(): zachowujemy doslowne --projekt rowniez przez powershell/pwsh -File.
# ASCII w samym skrypcie zapewnia zgodnosc kodowania z Windows PowerShell 5.1.
$ErrorActionPreference = 'Stop'

function Show-Usage {
 Write-Host 'Uzycie: .\INSTALUJ-TOOLBOX.ps1 --projekt "path/to/dir" [--aktualizuj]'
 Write-Host 'Instaluje do .opencode istniejacego projektu. Domyslnie pomija istniejace elementy.'
 Write-Host '--aktualizuj: zastepuje zmienione pliki z backupem; zachowuje notesy i cases/.'
}

function Get-ExistingEntry([string]$Path) {
 # Enumeracja wpisow nie wymaga istnienia celu dowiazania (takze w PS 5.1).
 $parent = [System.IO.Path]::GetDirectoryName($Path)
 $name = [System.IO.Path]::GetFileName($Path)
 if ([System.IO.Directory]::Exists($parent)) {
  $directory = [System.IO.DirectoryInfo]$parent
  $directory.GetFileSystemInfos() | Where-Object { $_.Name -eq $name }
 }
}

function Assert-NoLink($Item) {
 if ($Item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
  throw "Dowiazanie lub junction w drzewie: $($Item.FullName)"
 }
 if ($Item.Attributes -band [System.IO.FileAttributes]::Device) {
  throw "Nieobslugiwany typ pliku: $($Item.FullName)"
 }
}

function Assert-LocalDirectory([string]$Path) {
 $item = Get-ExistingEntry $Path
 if ($null -ne $item) {
  Assert-NoLink $item
  if ($item -isnot [System.IO.DirectoryInfo]) {
   throw "Sciezka nie jest katalogiem: $Path"
  }
 }
}

function Assert-Tree($Item) {
 if ($null -eq $Item) { return }
 Assert-NoLink $Item
 if ($Item -is [System.IO.DirectoryInfo]) {
  foreach ($child in $Item.GetFileSystemInfos()) { Assert-Tree $child }
 } elseif ($Item -isnot [System.IO.FileInfo]) {
  throw "Nieobslugiwany typ pliku: $($Item.FullName)"
 }
}

function Assert-Pairs($Source, [string]$Target) {
 $existing = Get-ExistingEntry $Target
 if ($Source -is [System.IO.DirectoryInfo]) {
  if ($null -ne $existing -and $existing -isnot [System.IO.DirectoryInfo]) {
   throw "Konflikt katalog/plik: $Target"
  }
  foreach ($child in $Source.GetFileSystemInfos()) {
   Assert-Pairs $child (Join-Path $Target $child.Name)
  }
 } elseif ($null -ne $existing -and $existing -isnot [System.IO.FileInfo]) {
  throw "Konflikt plik/katalog: $Target"
 }
}

function Ensure-Backup {
 if ([string]::IsNullOrEmpty($script:backup)) {
  $name = 'toolbox-backup-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N')
  $script:backup = Join-Path $script:dst $name
  [System.IO.Directory]::CreateDirectory($script:backup) | Out-Null
 }
}

function Copy-Update($Source, [string]$Target, [string]$Relative) {
 if ($Source -is [System.IO.DirectoryInfo]) {
  [System.IO.Directory]::CreateDirectory($Target) | Out-Null
  foreach ($child in $Source.GetFileSystemInfos()) {
   Copy-Update $child (Join-Path $Target $child.Name) "$Relative/$($child.Name)"
  }
  return
 }
 $existing = Get-ExistingEntry $Target
 if ($null -ne $existing) {
  if ($Relative.StartsWith('skills/game-recon/references/engines/')) {
   $script:skipped++
   return
  }
  $sourceHash = (Get-FileHash -LiteralPath $Source.FullName -Algorithm SHA256).Hash
  $targetHash = (Get-FileHash -LiteralPath $Target -Algorithm SHA256).Hash
  if ($sourceHash -eq $targetHash) {
   $script:skipped++
   return
  }
  Ensure-Backup
  $save = Join-Path $script:backup $Relative
  [System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($save)) | Out-Null
  [System.IO.File]::Copy($Target, $save, $false)
 }

 # Zastepuj wpis pliku, nie zawartosc istniejacego inode/hardlinka.
 # Brak transakcji calej paczki: po bledzie zachowujemy backup.
 $temporary = $Target + '.toolbox-' + [guid]::NewGuid().ToString('N')
 try {
  [System.IO.File]::Copy($Source.FullName, $temporary, $false)
  if ($null -ne $existing) {
   [System.IO.File]::Replace($temporary, $Target, $null)
   $script:changed++
  } else {
   [System.IO.File]::Move($temporary, $Target)
   $script:added++
  }
 } finally {
  if ([System.IO.File]::Exists($temporary)) { [System.IO.File]::Delete($temporary) }
 }
}

try {
 if ($args.Count -eq 1 -and ($args[0] -ceq '--help' -or $args[0] -ceq '-h')) {
  Show-Usage
  exit 0
 }
 $update = $args.Count -eq 3 -and $args[2] -ceq '--aktualizuj'
 if ($args.Count -ne 2 -and -not $update) {
  Show-Usage
  throw 'Podaj --projekt ze sciezka i opcjonalnie --aktualizuj.'
 }
 if ($args[0] -cne '--projekt') {
  throw "Nieznany argument: $($args[0]). Uzyj --projekt lub --help."
 }
 if ([string]::IsNullOrEmpty($args[1])) { throw 'Sciezka projektu nie moze byc pusta.' }
 $project = Get-Item -LiteralPath $args[1] -Force
 if (-not $project.PSIsContainer -or $project.PSProvider.Name -ne 'FileSystem') {
  throw "Sciezka projektu nie jest katalogiem systemu plikow: $($args[1])"
 }
 $src = (Get-Item -LiteralPath $PSScriptRoot -Force).FullName
 if ($src.Contains("`n") -or $src.Contains("`r")) { throw 'Sciezka toolboxa zawiera nowa linie.' }
 $script:dst = Join-Path $project.FullName '.opencode'
 $sections = @('agents', 'commands', 'skills')
 Assert-LocalDirectory $dst
 Assert-LocalDirectory (Join-Path $src '.opencode')
 foreach ($section in $sections) {
  Assert-LocalDirectory (Join-Path $dst $section)
  $source = Get-ExistingEntry (Join-Path $src ".opencode/$section")
  if ($null -eq $source -or $source -isnot [System.IO.DirectoryInfo]) {
   throw "Brak sekcji w paczce: $section"
  }
  Assert-Tree $source
  if ($update) {
   Assert-Tree (Get-ExistingEntry (Join-Path $dst $section))
   Assert-Pairs $source (Join-Path $dst $section)
  }
 }

 $newPointer = Join-Path $dst 'TOOLBOXSPOLSZCZEN.txt'
 $oldPointer = Join-Path $dst 'PROJEKTSPOLSZCZENAI.txt'
 $pointers = @($newPointer, $oldPointer)
 $conflicts = @()
 foreach ($pointer in $pointers) {
  $pointerEntry = Get-ExistingEntry $pointer
  if ($null -eq $pointerEntry) { continue }
  Assert-NoLink $pointerEntry
  if ($pointerEntry -isnot [System.IO.FileInfo]) { throw "Wskazanie toolboxa nie jest plikiem: $pointer" }
  $lines = [System.IO.File]::ReadAllLines($pointer)
  if ($lines.Count -eq 0 -or $lines[0] -cne $src) {
   $previous = if ($lines.Count -gt 0) { $lines[0] } else { '' }
   if (-not $update) { throw "Projekt wskazuje inny toolbox ($pointer): $previous. Uzyj --aktualizuj, aby zatwierdzic zmiane." }
   $conflicts += "${pointer}: $previous"
  }
 }
 if ($conflicts.Count -gt 0) {
  Write-Host 'Projekt wskazuje inny toolbox:'
  foreach ($conflict in $conflicts) { Write-Host $conflict }
  Write-Host "Nowy toolbox: $src"
  Write-Host 'Zmiana dotyczy wskaznika zrodla; nie przenosi wiedzy ze starego toolboxa.'
  # Kod znaku zachowuje ASCII skryptu dla PS 5.1, ale wyswietla "Nadpisac" z c-kreska.
  Write-Host ("Nadpisa{0}? [t/N] " -f [char]0x0107) -NoNewline
  $answer = [Console]::ReadLine()
  if ($answer -cne 't' -and $answer -cne 'T') {
   throw 'Anulowano aktualizacje; nic nie zmieniono.'
  }
 }

 $script:backup = ''
 $script:added = 0
 $script:changed = 0
 $script:skipped = 0
 $copied = 0
 foreach ($section in $sections) {
  $dest = Join-Path $dst $section
  [System.IO.Directory]::CreateDirectory($dest) | Out-Null
  $source = [System.IO.DirectoryInfo](Join-Path $src ".opencode/$section")
  foreach ($item in $source.GetFileSystemInfos()) {
   $target = Join-Path $dest $item.Name
   if ($update) {
    Copy-Update $item $target "$section/$($item.Name)"
   } elseif ($null -ne (Get-ExistingEntry $target)) {
    Write-Host "Pomijam istniejacy: $target"
    $script:skipped++
   } else {
    Copy-Item -LiteralPath $item.FullName -Destination $target -Recurse -Force
    $copied++
   }
  }
 }
 $encoding = New-Object System.Text.UTF8Encoding($false)
 $bytes = $encoding.GetBytes($src + "`n")
 foreach ($pointer in $pointers) {
  $pointerEntry = Get-ExistingEntry $pointer
  if ($null -eq $pointerEntry -and $pointer -cne $newPointer) { continue }
  if ($null -ne $pointerEntry) {
   $lines = [System.IO.File]::ReadAllLines($pointer)
   if ($lines.Count -gt 0 -and $lines[0] -ceq $src) { continue }
   Ensure-Backup
   [System.IO.File]::Copy($pointer, (Join-Path $backup $pointerEntry.Name), $false)
  }
  $temporary = $pointer + '.toolbox-' + [guid]::NewGuid().ToString('N')
  try {
   $stream = [System.IO.File]::Open($temporary, [System.IO.FileMode]::CreateNew)
   try { $stream.Write($bytes, 0, $bytes.Length) } finally { $stream.Dispose() }
   if ($null -ne $pointerEntry) {
    [System.IO.File]::Replace($temporary, $pointer, $null)
    $script:changed++
   } else {
    [System.IO.File]::Move($temporary, $pointer)
   }
  } finally {
   if ([System.IO.File]::Exists($temporary)) { [System.IO.File]::Delete($temporary) }
  }
 }
 Write-Host "Gotowe. Toolbox projektu: $dst"
 Write-Host "Zrodlo centralnej wiedzy: $src"
 if ($update) {
  Write-Host "Pliki: dodano $added; zmieniono $changed; pominieto $skipped."
 } else {
  Write-Host "Skopiowano elementow: $copied; pominieto: $skipped."
 }
 if ($backup) { Write-Host "Backup zmienionych plikow: $backup" }
 Write-Host "Uruchom opencode w katalogu: $($project.FullName)"
 # Pokaz komendy faktycznie znajdujace sie w katalogu projektu.
  $commandFiles = @(Get-ChildItem -LiteralPath (Join-Path $dst 'commands') -File -Filter '*.md' | Sort-Object Name)
  $commandNames = @($commandFiles | ForEach-Object { '/' + $_.BaseName })
  $list = if ($commandNames.Count -gt 0) { $commandNames -join ', ' } else { '(brak)' }
  Write-Host "Komendy: $list. Konfiguracja globalna bez zmian."
} catch {
 [Console]::Error.WriteLine("Blad: $($_.Exception.Message)")
 exit 1
}
