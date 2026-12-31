# Windows PowerShell 5.1+ / PowerShell 7. Trusted pinned installer; no elevation.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true,Position=0)][ValidateSet('install','bin-dir','uninstall')][string]$Action,
    [string]$Archive,
    [string]$Sha256,
    [string]$Destination
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$Version = '0.1.0'
$Target = 'windows-x86_64'
$Folder = "slay-$Version-$Target"
$FileName = "$Folder.zip"
$RecordName = '.slay-native-install.json'
$Members = @('slay.exe','LICENSE','NOTICE.md','USAGE.md','BLOOD-LICENSE','BLOOD-THIRD-PARTY-NOTICES.md','BLOOD-UNICODE-LICENSE.txt')
$MaxArchive = 268435456
$MaxMember = 134217728

function Assert-Platform {
    if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) { throw 'Unsupported OS' }
    # Ask for the actual OS architecture, not the current PowerShell process.
    try { $Architecture = [System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture.ToString() }
    catch { $Processors = @(Get-CimInstance Win32_Processor); $Architecture = if ($Processors.Count -gt 0 -and @($Processors | Where-Object Architecture -ne 9).Count -eq 0 -and [Environment]::Is64BitOperatingSystem) { 'X64' } else { 'Unsupported' } }
    if ($Architecture -ne 'X64') { throw 'Unsupported native Windows architecture' }
}
function Get-Digest([string]$Value) {
    if ($Value -cnotmatch '^[0-9a-fA-F]{64}$') { throw 'Provide an independently trusted 64-character SHA-256' }
    return $Value.ToLowerInvariant()
}
function Hash-File([string]$Path) { return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
function Get-OrdinaryItem([string]$Path,[bool]$Directory) {
    $Item = Get-Item -LiteralPath $Path -Force
    if (($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or [bool]$Item.PSIsContainer -ne $Directory) {
        throw "Refusing a link, reparse point or unexpected type: $Path"
    }
    return $Item
}
function New-OrdinaryDirectory([string]$Path) {
    New-Item -Path $Path -ItemType Directory -ErrorAction Stop | Out-Null
    Get-OrdinaryItem $Path $true | Out-Null
}
function Assert-OrdinaryAncestors([string]$Path) {
    $Parent = [IO.DirectoryInfo]::new($Path)
    while ($null -ne $Parent) { Get-OrdinaryItem $Parent.FullName $true | Out-Null; $Parent = $Parent.Parent }
}
function Resolve-InstallDirectory([string]$Requested,[bool]$Creating) {
    if ([string]::IsNullOrWhiteSpace($Requested)) {
        if ([string]::IsNullOrWhiteSpace($env:LOCALAPPDATA)) { throw 'LOCALAPPDATA missing' }
        $Parent = [IO.Path]::GetFullPath($env:LOCALAPPDATA)
        Assert-OrdinaryAncestors $Parent
        foreach ($Part in @('Slay','bin')) {
            $Parent = Join-Path $Parent $Part
            if ($Creating -and -not (Test-Path -LiteralPath $Parent)) { New-OrdinaryDirectory $Parent }
            Get-OrdinaryItem $Parent $true | Out-Null
        }
        $Requested = Join-Path $Parent $Folder
    }
    $Path = [IO.Path]::GetFullPath($Requested)
    if ($Path -cnotmatch '^[A-Za-z]:\\[^:]+$' -or $Path -match '[\r\n]' -or [IO.Path]::GetFileName($Path) -match '^[. ]+$') { throw 'Expected an ordinary absolute drive installation directory' }
    # Check every existing ancestor through the drive root; never follow a
    # reparse parent of the installer-owned directory.
    Assert-OrdinaryAncestors ([IO.Path]::GetDirectoryName($Path))
    return $Path
}
function Copy-NewFile([string]$From,[string]$To) {
    $InputStream = [IO.File]::OpenRead($From)
    try {
        $OutputStream = [IO.File]::Open($To,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
        try { $InputStream.CopyTo($OutputStream) } finally { $OutputStream.Dispose() }
    } finally { $InputStream.Dispose() }
}
function Assert-NativeBinary([string]$Path) {
    $Reader = [IO.BinaryReader]::new([IO.File]::OpenRead($Path))
    try {
        if ($Reader.BaseStream.Length -lt 64 -or $Reader.ReadUInt16() -ne 0x5A4D) { throw 'Not a PE executable' }
        $Reader.BaseStream.Position = 60
        $Offset = $Reader.ReadUInt32()
        if ($Offset -lt 64 -or $Offset -gt ($Reader.BaseStream.Length - 24)) { throw 'Invalid PE header' }
        $Reader.BaseStream.Position = $Offset
        if ($Reader.ReadUInt32() -ne 0x4550 -or $Reader.ReadUInt16() -ne 0x8664) { throw 'Executable CPU/format mismatch' }
    } finally { $Reader.Dispose() }
}
function Install-Slay {
    if ([string]::IsNullOrWhiteSpace($Archive)) { throw 'Provide a local ZIP or the exact approved release URL' }
    $Expected = Get-Digest $Sha256
    $Temp = Join-Path ([IO.Path]::GetTempPath()) ('slay-install-' + [Guid]::NewGuid().ToString('N'))
    New-OrdinaryDirectory $Temp
    try {
        $ZipPath = Join-Path $Temp $FileName
        $ApprovedUrl = "https://github.com/ThunderKhan/slay/releases/download/v$Version/$FileName"
        if ($Archive -ceq $ApprovedUrl) {
            $Curl = Get-Command curl.exe -CommandType Application -ErrorAction Stop
            & $Curl.Source --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize $MaxArchive $Archive -o $ZipPath
            if ($LASTEXITCODE -ne 0) { throw 'Could not download the approved release' }
        } elseif ($Archive -match '://') { throw 'Not the exact official pinned release URL' }
        else {
            $Local = Get-OrdinaryItem ([IO.Path]::GetFullPath($Archive)) $false
            if ($Local.Name -cne $FileName -or $Local.Length -gt $MaxArchive) { throw 'Wrong archive name, version or size' }
            Copy-NewFile $Local.FullName $ZipPath
        }
        $ZipItem = Get-OrdinaryItem $ZipPath $false
        if ($ZipItem.Length -gt $MaxArchive -or (Hash-File $ZipPath) -cne $Expected) { throw 'Archive size/checksum mismatch' }
        Add-Type -AssemblyName System.IO.Compression
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $Zip = [IO.Compression.ZipFile]::OpenRead($ZipPath)
        try {
            if ($Zip.Entries.Count -ne $Members.Count) { throw 'Unexpected, missing or duplicate ZIP entries' }
            $Seen = @{}
            $Total = 0L
            foreach ($Entry in $Zip.Entries) {
                $Type = ($Entry.ExternalAttributes -shr 16) -band 0xF000
                if ($Members -cnotcontains $Entry.FullName -or $Seen.ContainsKey($Entry.FullName) -or $Type -ne 0x8000 -or $Entry.Length -gt $MaxMember) { throw 'Unexpected or non-regular ZIP entry' }
                $Seen[$Entry.FullName] = $true
                $Total += $Entry.Length
            }
            if ($Total -gt $MaxArchive) { throw 'Expanded ZIP exceeds size limit' }
            foreach ($Entry in $Zip.Entries) {
                $InputStream = $Entry.Open()
                try {
                    $OutputStream = [IO.File]::Open((Join-Path $Temp $Entry.FullName),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
                    try { $InputStream.CopyTo($OutputStream) } finally { $OutputStream.Dispose() }
                } finally { $InputStream.Dispose() }
            }
        } finally { $Zip.Dispose() }
        Assert-NativeBinary (Join-Path $Temp 'slay.exe')
        $Installed = Resolve-InstallDirectory $Destination $true
        if (Test-Path -LiteralPath $Installed) { throw 'Installation destination already exists' }
        New-OrdinaryDirectory $Installed
        $Hashes = [ordered]@{}
        foreach ($Name in $Members) {
            $File = Join-Path $Installed $Name
            Copy-NewFile (Join-Path $Temp $Name) $File
            $Hashes[$Name] = Hash-File $File
        }
        $Record = [ordered]@{ schema=1; version=$Version; target=$Target; directory=$Installed; archive_sha256=$Expected; members=$Hashes }
        $Data = [Text.Encoding]::UTF8.GetBytes(($Record | ConvertTo-Json -Depth 4) + "`n")
        $OutputStream = [IO.File]::Open((Join-Path $Installed $RecordName),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
        try { $OutputStream.Write($Data,0,$Data.Length) } finally { $OutputStream.Dispose() }
        Write-Output "Installed: $(Join-Path $Installed 'slay.exe')"
        Write-Output 'No PATH or system settings changed. To use the bare slay command, see docs/INSTALL_AGENT.md#run-slay-from-any-directory.'
    } finally {
        # Remove only our own known temporary files, never recursively delete.
        foreach ($Name in @($FileName)+$Members) {
            $Path = Join-Path $Temp $Name
            if (Test-Path -LiteralPath $Path) { [IO.File]::Delete($Path) }
        }
        [IO.Directory]::Delete($Temp,$false)
    }
}
function Get-CheckedInstall([bool]$Complete) {
    if ($Archive -or $Sha256) { throw "$Action does not accept an archive or digest" }
    $Installed = Resolve-InstallDirectory $Destination $false
    Get-OrdinaryItem $Installed $true | Out-Null
    $Manifest = Join-Path $Installed $RecordName
    if ((Get-OrdinaryItem $Manifest $false).Length -gt 16384) { throw 'Installation record too large' }
    $Record = Get-Content -LiteralPath $Manifest -Raw | ConvertFrom-Json
    $Keys = @('schema','version','target','directory','archive_sha256','members')
    if (@($Record.PSObject.Properties.Name).Count -ne $Keys.Count -or @(Compare-Object $Keys @($Record.PSObject.Properties.Name) -CaseSensitive).Count -ne 0 -or $Record.schema -ne 1 -or $Record.version -cne $Version -or $Record.target -cne $Target -or $Record.directory -cne $Installed) { throw 'Installation record does not match this location and version' }
    $null = Get-Digest $Record.archive_sha256
    $Names = @($Record.members.PSObject.Properties.Name)
    if ($Names.Count -ne $Members.Count -or @(Compare-Object $Names $Members -CaseSensitive).Count -ne 0) { throw 'Unexpected installation members' }
    # Listing the directory, rather than Test-Path alone, also sees dangling
    # reparse points. Refuse such a named member before changing anything.
    $Present = @{}
    $Entries = @(Get-ChildItem -LiteralPath $Installed -Force)
    foreach ($Item in $Entries) { if ($Members -contains $Item.Name) { $Present[$Item.Name] = $Item } }
    if ($Complete -and $Entries.Count -ne ($Members.Count + 1)) { throw 'Incomplete installation or unrecorded entries: use the absolute executable path instead' }
    foreach ($Name in $Members) {
        $Path = Join-Path $Installed $Name
        $Expected = Get-Digest ($Record.members.PSObject.Properties[$Name].Value)
        if ($Present.ContainsKey($Name)) {
            if ($Present[$Name].Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse point in install record: $Name" }
            if ((Get-OrdinaryItem $Path $false).Length -gt $MaxMember -or (Hash-File $Path) -cne $Expected) { throw "Changed installed member: $Name" }
        } elseif ($Complete) { throw "Missing installed member: $Name" }
    }
    return [pscustomobject]@{ Directory = $Installed; Manifest = $Manifest; Present = $Present }
}
function Write-BinDirectory {
    $Checked = Get-CheckedInstall $true
    if ($Checked.Directory.IndexOf([IO.Path]::PathSeparator) -ge 0) { throw 'Directory contains the PATH separator' }
    Write-Output $Checked.Directory
}
function Uninstall-Slay {
    $Checked = Get-CheckedInstall $false
    $Installed = $Checked.Directory
    $Manifest = $Checked.Manifest
    $Present = $Checked.Present
    # Known binary first; never recurse or remove unknown files.
    foreach ($Name in $Members) {
        $Path = Join-Path $Installed $Name
        if ($Present.ContainsKey($Name)) { Get-OrdinaryItem $Path $false | Out-Null; [IO.File]::Delete($Path) }
    }
    [IO.File]::Delete($Manifest)
    if (@(Get-ChildItem -LiteralPath $Installed -Force).Count -eq 0) { [IO.Directory]::Delete($Installed,$false) }
    else { Write-Output "Unrelated files remain in: $Installed" }
    Write-Output "Removed verified Slay files from: $Installed"
}
try {
    Assert-Platform
    switch ($Action) {
        'install'   { Install-Slay }
        'bin-dir'   { Write-BinDirectory }
        'uninstall' { Uninstall-Slay }
    }
} catch { Write-Error "slay install: $($_.Exception.Message)"; exit 1 }
