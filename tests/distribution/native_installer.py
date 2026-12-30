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

    def run(args,success=True):
        result=subprocess.run([*prefix,*args],cwd=root,env=env,capture_output=True,
                              encoding='utf-8',errors='replace',timeout=90)
        assert (result.returncode==0)==success,result
        return result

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
    sentinel=dest/'unrelated';sentinel.write_bytes(b'preserve')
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
    (custom/binary_name).rename(root/'first-owned-file')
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
