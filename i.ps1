# SLAY source preview launcher. No public binary release.
# Run by the documented immutable, buffered one-paste command.
# Variables are private to this scope; the user process PATH is only appended
# after the separately checksum-verified bootstrap has verified the native install.
& {
    $ErrorActionPreference = 'Stop'
    $p = Join-Path ([IO.Path]::GetTempPath()) ('slay-bootstrap-' + [Guid]::NewGuid() + '.py')
    [IO.File]::Open($p, [IO.FileMode]::CreateNew).Dispose()
    try {
        curl.exe --fail --silent --show-error --location --proto "=https" --proto-redir "=https" `
            --max-time 60 --max-filesize 1048576 `
            "https://raw.githubusercontent.com/ThunderKhan/slay/89542cf5135508de3d549ef7f9f05c87b7416a5e/tools/preview_install.py" -o $p
        if ($LASTEXITCODE -ne 0 -or (Get-FileHash -LiteralPath $p -Algorithm SHA256 -ErrorAction Stop).Hash -ine '4919378788398ebdca8067fd2e09434b05aad93ffe4dc1b0d7dd8013730be5f5') {
            throw 'Bootstrap checksum/download mismatch'
        }
        $encoded = & python -I $p install --base64
        if ($LASTEXITCODE -ne 0 -or -not $encoded) { throw 'SLAY preview installation failed' }
        $dir = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String([string]$encoded))
        if (Get-Command slay -ErrorAction SilentlyContinue) {
            Write-Output ('Installed at ' + $dir + '; existing slay left unchanged.')
            return
        }
        $oldPath = $env:Path
        try {
            $env:Path = if ($env:Path) { $env:Path + ';' + $dir } else { $dir }
            $resolved = Get-Command slay -CommandType Application -ErrorAction SilentlyContinue
            if (-not $resolved -or $resolved.Source -ine (Join-Path $dir 'slay.exe')) {
                throw 'Could not resolve installed slay; PATH unchanged'
            }
            slay --version
            if ($LASTEXITCODE -ne 0) { throw 'Installed slay version check failed; PATH unchanged' }
        } catch {
            $env:Path = $oldPath
            throw
        }
    } finally {
        Remove-Item -LiteralPath $p -ErrorAction Stop
    }
}
