"""Run the actual OS-native installer scripts against local, trusted fixtures."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import zipfile


ROOT=Path(__file__).resolve().parents[2]


def verify(bundle,digest,root,env,host,version,binary_name,verify_product):
    root.mkdir()
    home=root/'native user home with spaces';home.mkdir()
    env=dict(env,HOME=str(home),USERPROFILE=str(home))
    if host=='windows-x86_64':
        local=home/'Local AppData';local.mkdir()
        env.update(LOCALAPPDATA=str(local),TEMP=str(root),TMP=str(root))
        shell=shutil.which('powershell.exe')
        assert shell,'Windows PowerShell 5.1 is required for installer acceptance'
        prefix=[shell,'-NoProfile','-NonInteractive','-File',ROOT/'tools/install.ps1']
        dest=local/'Slay'/'bin'/f'slay-{version}-{host}'
        record='.slay-native-install.json'
        def install(archive,expected,path=None):
            return ['install','-Archive',archive,'-Sha256',expected,*(['-Destination',path] if path else [])]
        def uninstall(path=None): return ['uninstall',*(['-Destination',path] if path else [])]
    else:
        env['TMPDIR']=str(root)
        prefix=['/bin/sh',ROOT/'tools/install.sh']
        dest=home/'.local'/'bin'/f'slay-{version}-{host}'
        record='.slay-native-install'
        def install(archive,expected,path=None): return ['install',archive,expected,*([path] if path else [])]
        def uninstall(path=None): return ['uninstall',*([path] if path else [])]

    def bin_dir(path=None):
        return ['bin-dir', *(['-Destination',path] if path and host=='windows-x86_64' else [path] if path else [])]

    def run(args,success=True):
        result=subprocess.run([*prefix,*args],cwd=root,env=env,capture_output=True,
                              encoding='utf-8',errors='replace',timeout=90)
        assert (result.returncode==0)==success,result
        return result

    run(bin_dir(),False)
    run(install(bundle,'0'*64),False)
    assert not dest.exists()
    # The URL is a forbidden host, so no request is sent. Only the exact
    # version/target official URL may be fetched by the production installer.
    run(install('https://example.invalid/'+bundle.name,digest),False)
    assert not dest.exists()
    malformed=root/bundle.name
    malformed.write_bytes(b'invalid ZIP')
    run(install(malformed,hashlib.sha256(malformed.read_bytes()).hexdigest()),False)
    assert not dest.exists()
    with zipfile.ZipFile(bundle) as original,zipfile.ZipFile(malformed,'w') as changed:
        for info in original.infolist():
            data=original.read(info.filename)
            if info.filename=='LICENSE': info.external_attr=0o120777<<16
            changed.writestr(info,data)
    run(install(malformed,hashlib.sha256(malformed.read_bytes()).hexdigest()),False)
    assert not dest.exists()
    with zipfile.ZipFile(bundle) as original,zipfile.ZipFile(malformed,'w') as changed:
        for info in original.infolist():
            changed.writestr(info,original.read(info.filename) if info.filename!=binary_name else b'wrong architecture')
    run(install(malformed,hashlib.sha256(malformed.read_bytes()).hexdigest()),False)
    assert not dest.exists()
    result=run(install(bundle,digest))
    assert 'Installed:' in result.stdout and (dest/record).is_file(),result
    with zipfile.ZipFile(bundle) as archive:
        assert all((dest/info.filename).read_bytes()==archive.read(info.filename) for info in archive.infolist())
    exe=dest/binary_name
    assert subprocess.check_output([exe,'--version'],env=env,encoding='utf-8',timeout=10).strip()=='v'+version
    # Run the exact documented opt-in against an existing shell function.
    # The install remains accessible by absolute path, but the user's command wins.
    guide=(ROOT/'docs'/'INSTALL_AGENT.md').read_text(encoding='utf-8').split('## Run `slay` from any directory',1)[1]
    language='powershell' if host=='windows-x86_64' else 'sh'
    example=guide.split('```'+language+'\n',1)[1].split('\n```',1)[0]
    if host=='windows-x86_64':
        collision=[shell,'-NoProfile','-NonInteractive','-Command',
                   "function slay { 'existing-slay' }; $before=$env:Path\n"+example+
                   "\nif ($before -cne $env:Path -or (slay) -ne 'existing-slay') {exit 3}"]
    else:
        collision=['/bin/sh','-c',"slay() { printf '%s' existing-slay; }; before=$PATH\n"+example+
                   '\ntest "$before" = "$PATH" && test "$(slay)" = existing-slay']
    assert 'Already resolved; ' in subprocess.check_output(collision,cwd=ROOT,env=env,encoding='utf-8',timeout=45)
    printed=run(bin_dir()).stdout.splitlines()
    assert printed==[str(dest.resolve())],printed
    # Resolve the bare name in a clean child shell from a different directory.
    # No machine or user PATH, alias, profile or registry entry is modified.
    path_fixture=root/'empty path';path_fixture.mkdir()
    session=dict(env,PATH=str(path_fixture),SLAY_CHECKED_DIR=printed[0],SLAY_CHECKED_EXE=str(exe))
    if host=='windows-x86_64':
        code=r"""$ErrorActionPreference='Stop'
if (Get-Command slay -ErrorAction SilentlyContinue) {throw 'Unexpected name collision'}
$env:Path = if ($env:Path) { $env:Path+';'+$env:SLAY_CHECKED_DIR } else { $env:SLAY_CHECKED_DIR }
if ((Get-Command slay -CommandType Application).Source -ine $env:SLAY_CHECKED_EXE) {throw 'Resolved the wrong slay'}
slay --version
exit $LASTEXITCODE"""
        cmd=[shell,'-NoProfile','-NonInteractive','-Command',code]
    else:
        code='''set -eu
if command -v slay >/dev/null 2>&1; then exit 1; fi
export PATH="$PATH:$SLAY_CHECKED_DIR"
test "$(command -v slay)" = "$SLAY_CHECKED_EXE"
slay --version'''
        cmd=['/bin/sh','-c',code]
    assert subprocess.check_output(cmd,env=session,cwd=root,encoding='utf-8',timeout=30).strip()=='v'+version
    # Any change to a recorded file invalidates PATH activation, even before
    # the user has attempted an uninstall. Restore only this disposable fixture.
    notice=dest/'NOTICE.md';original_notice=notice.read_bytes()
    notice.write_bytes(original_notice+b'changed')
    assert not run(bin_dir(),False).stdout.strip()
    notice.write_bytes(original_notice)
    sentinel=dest/'unrelated';sentinel.write_bytes(b'preserve')
    assert not run(bin_dir(),False).stdout.strip()
    run(install(bundle,digest),False)
    assert sentinel.read_bytes()==b'preserve'
    # Product acceptance uses the actual installed executable, native shell
    # and the fake home. It never invokes deletion on a real project.
    result=verify_product(exe,env)
    usage=dest/'USAGE.md';original=usage.read_bytes();usage.write_bytes(original+b'changed')
    run(uninstall(),False)
    assert exe.exists() and sentinel.read_bytes()==b'preserve'
    usage.write_bytes(original)
    foreign=root/'foreign';foreign.mkdir()
    (foreign/record).write_bytes((dest/record).read_bytes())
    (foreign/binary_name).write_bytes(b'preserve foreign executable')
    run(uninstall(foreign),False)
    assert (foreign/binary_name).read_bytes()==b'preserve foreign executable'
    run(uninstall())
    assert list(dest.iterdir())==[sentinel] and sentinel.read_bytes()==b'preserve'
    # A custom install interrupted after its first owned file was removed can
    # resume. Move that fixture member aside to model the on-disk state; don't
    # inject a signal or mistake this for native product deletion recovery.
    custom=root/'custom install with spaces'
    run(install(bundle,digest,custom))
    assert run(bin_dir(custom)).stdout.splitlines()==[str(custom.resolve())]
    (custom/binary_name).rename(root/'first-owned-file')
    assert not run(bin_dir(custom),False).stdout.strip()
    keep=custom/'unrelated';keep.write_bytes(b'keep custom file')
    changed=custom/'USAGE.md';original=changed.read_bytes()
    changed.write_bytes(original+b'personal note')
    before={p.name:p.read_bytes() for p in custom.iterdir()}
    run(uninstall(custom),False)
    assert {p.name:p.read_bytes() for p in custom.iterdir()}==before
    changed.write_bytes(original)
    run(uninstall(custom))
    assert list(custom.iterdir())==[keep] and keep.read_bytes()==b'keep custom file'
    return result
