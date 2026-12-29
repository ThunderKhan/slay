"""End-user acceptance against an extracted native executable, not a debug build.

Only self-created disposable projects are scanned or selected. Platform policy
is an explicit expectation, never inferred from a failing deletion.
"""
import argparse
import contextlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile

POLICIES = ('required', 'refused')
MARKER = b'installed-product candidate\0\xff'
OUTSIDE = b'outside scan root: preserved'
SIBLING = b'ordinary source: preserved'


def plain_kind(path):
    info = path.lstat()
    if (getattr(info, 'st_file_attributes', 0) & 0x400) or stat.S_ISLNK(info.st_mode):
        raise AssertionError(f'unexpected reparse/link in fixture: {path.name}')
    if stat.S_ISDIR(info.st_mode):
        return 'directory'
    if stat.S_ISREG(info.st_mode):
        return 'file'
    if stat.S_ISFIFO(info.st_mode):
        return 'fifo'
    raise AssertionError(f'unexpected special fixture object: {path.name}')


def snapshot(root):
    """A bounded, no-follow inventory of our fixtures; never open a FIFO/link."""
    result = {}
    work = [root]
    while work:
        path = work.pop()
        kind = plain_kind(path)
        rel = path.relative_to(root).as_posix()
        assert len(result) < 100, 'fixture inventory exceeded its bound'
        if kind == 'directory':
            result[rel] = (kind, None)
            work.extend(path.iterdir())
        elif kind == 'file':
            assert path.stat().st_size < 8192, 'unexpected fixture bytes'
            result[rel] = (kind, path.read_bytes())
        else:
            result[rel] = (kind, None)
    return result


class Fixture:
    def __init__(self, parent, label, count=2):
        self.base = parent / label
        self.base.mkdir()
        self.root = self.base / 'workspace with spaces'
        self.targets = [self.root / name / 'node_modules' for name in ('café app','zeta app')[:count]]
        for target in self.targets:
            (target / 'nested').mkdir(parents=True)
            (target / 'keep.bin').write_bytes(MARKER)
            (target / 'nested/dependency.txt').write_bytes(b'disposable dependency')
        self.sibling = self.root / 'source.txt'
        self.sibling.write_bytes(SIBLING)
        self.outside = self.base / 'outside.txt'
        self.outside.write_bytes(OUTSIDE)
        self.before = snapshot(self.base)

    def intact(self):
        assert snapshot(self.base) == self.before, 'fixture mutated unexpectedly'

    def sentinels(self):
        assert plain_kind(self.outside) == 'file' and self.outside.read_bytes() == OUTSIDE
        assert plain_kind(self.sibling) == 'file' and self.sibling.read_bytes() == SIBLING

    def removed(self):
        expected = dict(self.before)
        for target in self.targets:
            prefix = target.relative_to(self.base).as_posix()
            expected = {k:v for k,v in expected.items() if k != prefix and not k.startswith(prefix+'/')}
        assert snapshot(self.base) == expected, 'unexpected deletion or residual staging files'
        self.sentinels()


def cli(binary, env, fixture, args, answer=None):
    command = [binary, '-d', str(fixture.root), '-t', 'node_modules', '--no-stats', '--include-sensitive', *args]
    result = subprocess.run(command, cwd=fixture.base, env=env, input=answer,
                            capture_output=True, encoding='utf-8', timeout=20)
    assert '\x1b' not in result.stdout and '\x1b' not in result.stderr, 'redirected output contains ANSI'
    return result


def rows_for(result, fixture, stream, expected_success=None):
    if stream:
        events = [json.loads(line) for line in result.stdout.splitlines()]
        assert all(event.get('version') == 1 and 'result' in event for event in events), events
        rows = [event['result'] for event in events]
    else:
        doc = json.loads(result.stdout)
        assert isinstance(doc,dict) and isinstance(doc.get('results'),list), doc
        rows = doc['results']
    assert len(rows) == len(fixture.targets), (result, rows)
    # Compare lexical native paths even after a successful deletion.
    def normalize(path):
        native=os.path.normcase(os.path.abspath(path))
        # Accept the same drive-absolute Windows path with a verbatim prefix;
        # don't normalize arbitrary device names or follow user-provided links.
        if os.name=="nt" and native.startswith('\\\\?\\') and re.match(r'^\\\\\?\\[a-z]:\\',native):
            native=native[4:]
        return native
    assert {normalize(row['path']) for row in rows} == {normalize(p) for p in fixture.targets}, rows
    for row in rows:
        assert row['size'] is None and row['projectModificationTime'] is None, row
        assert isinstance(row['riskAnalysis']['isSensitive'],bool), row
        if expected_success is None:
            assert 'deletion' not in row, row
        else:
            assert row['deletion']['success'] is expected_success, row
            if not expected_success:
                assert isinstance(row['deletion']['error'],str) and row['deletion']['error'],row
    return rows


def successful_recovery_notices(result,fixture,preview):
    # Windows guard may announce its quarantine location before the first
    # mutation, so a terminated process still leaves an actionable location.
    # Successful runs may contain only these exact informational messages;
    # every announced stage must belong to one disposable candidate and be gone.
    lines=result.stderr.splitlines()
    if preview:
        assert not lines,result
        return
    if not lines:return
    parents={os.path.normcase(os.path.abspath(target.parent)) for target in fixture.targets}
    seen=set()
    prefix='Guarded removal recovery location: '
    suffix=' (if interrupted).'
    for line in lines:
        assert line.startswith(prefix) and line.endswith(suffix),result
        stage=Path(json.loads(line[len(prefix):-len(suffix)]))
        assert stage.is_absolute() and re.fullmatch(r'\.slay-[0-9a-f]{32}',stage.name),result
        parent=os.path.normcase(os.path.abspath(stage.parent))
        assert parent in parents and parent not in seen and not stage.exists() and not stage.is_symlink(),result
        seen.add(parent)
    assert seen==parents,result


def text_result(result, fixture, policy, preview):
    count=len(fixture.targets)
    action = 'Dry run: would delete' if preview else 'Done: deleted'
    if policy == 'required':
        assert result.returncode == 0 and f'{action} {count} folder' in result.stdout, result
        assert 'failed' not in result.stdout, result
        successful_recovery_notices(result,fixture,preview)
    else:
        assert result.returncode != 0 and f'{action} 0 folders' in result.stdout, result
        assert f'{count} failed' in result.stdout and 'Failed:' in result.stderr, result


@contextlib.contextmanager
def deny_delete(path):
    """Real Win32 lock on one disposable ordinary marker; no named processes."""
    import ctypes as c
    from ctypes import wintypes as w
    kernel = c.WinDLL('kernel32', use_last_error=True)
    create = kernel.CreateFileW
    create.argtypes = [w.LPCWSTR,w.DWORD,w.DWORD,c.c_void_p,w.DWORD,w.DWORD,w.HANDLE]
    create.restype = w.HANDLE
    close = kernel.CloseHandle
    close.argtypes = [w.HANDLE]
    close.restype = w.BOOL
    # Read access, share read only (no write/delete); final no-follow open.
    handle = create(str(path),0x80000000,1,None,3,0x00200080,None)
    if handle in (None,c.c_void_p(-1).value):
        raise c.WinError(c.get_last_error())
    try:
        yield
    finally:
        if not close(handle):
            raise c.WinError(c.get_last_error())


def stages(fixture):
    # Real staging is adjacent to the candidate, inside the generated root.
    return [p for target in fixture.targets for p in target.parent.iterdir()
            if p.name.startswith('.slay-')]


def recovery_observation(result, fixture):
    found = stages(fixture)
    fixture.sentinels()
    if not found:
        # Unsupported and ordinary obstruction refusal are not staged-recovery proof.
        fixture.intact()
        return {'outcome':'refused-before-staging','recovery_observed':False}
    assert len(found) == 1 and plain_kind(found[0]) == 'directory', found
    stage = found[0]
    # A recovery message must name a real private stage inside this fixture.
    # Current native diagnostics use a JSON-escaped absolute path; allow the
    # same path's plain spelling, but not a generic unbound error message.
    encoded = [str(stage),json.dumps(str(stage),ensure_ascii=False),json.dumps(str(stage.as_posix()),ensure_ascii=False)]
    assert any(value in result.stderr for value in encoded), (
        'staged interruption did not identify its real recovery directory',result.stderr)
    assert re.search(r'(?i)inspect|recover|interrupt',result.stderr),result.stderr
    # Never move or delete recovered data as part of testing. Verify that the
    # unique ordinary marker survives in the original or the recovered slot.
    leaves = []
    for root in [stage,*[t for t in fixture.targets if t.exists()]]:
        inventory = snapshot(root)
        leaves.extend(v for v in inventory.values() if v == ('file',MARKER))
    assert len(leaves) == 1, 'staged interruption lost or duplicated the marker'
    return {'outcome':'staged-recovery-verified','recovery_observed':True}


def obstruction(parent,binary,env,kind):
    fixture = Fixture(parent,'obstruction-'+kind,count=1)
    target=fixture.targets[0]
    marker=target/'keep.bin'
    if kind=='locked':
        context=deny_delete(marker)
        detail='Win32 retained read handle denies delete sharing'
    elif kind=='readonly':
        marker.chmod(stat.S_IREAD)
        assert marker.stat().st_file_attributes & stat.FILE_ATTRIBUTE_READONLY
        context=contextlib.nullcontext()
        detail='Windows read-only ordinary marker'
    else:
        # Unsupported special entry, not a symlink or a real device.
        assert kind=='fifo'
        os.mkfifo(target/'special-fifo',0o600)
        fixture.before=snapshot(fixture.base)
        context=contextlib.nullcontext()
        detail='disposable FIFO'
    with context:
        result=cli(binary,env,fixture,['--json','-D','-y'])
        assert result.returncode != 0,result
        rows_for(result,fixture,False,False)
    outcome=recovery_observation(result,fixture)
    outcome['obstruction']=detail
    if kind=='readonly':
        # Verify the original file attribute survived too; restore only our
        # verified disposable marker's write bit for test-fixture cleanup.
        paths=[]
        for root in [*stages(fixture), *[x for x in fixture.targets if x.exists()]]:
            paths.extend(root/name for name,value in snapshot(root).items() if value==('file',MARKER))
        assert len(paths)==1 and paths[0].lstat().st_file_attributes & stat.FILE_ATTRIBUTE_READONLY
        paths[0].chmod(stat.S_IREAD|stat.S_IWRITE)
    return outcome



def verify(binary,parent,policy,env):
    assert policy in POLICIES
    parent.mkdir()  # dedicated, never reused
    # Read-only scan and destructive-intent cancellation are distinct tests.
    fixture = Fixture(parent,'read-and-confirm')
    for mode in ('--json','--json-stream'):
        result=cli(binary,env,fixture,[mode]);assert result.returncode == 0,result
        rows_for(result,fixture,mode=='--json-stream');fixture.intact()
    cancelled=cli(binary,env,fixture,['-D'],answer='n\n')
    assert cancelled.returncode == 0 and 'Remove 2 folders' in cancelled.stdout and 'Cancelled.' in cancelled.stdout,cancelled
    fixture.intact()
    # Observe actual confirmation, not simply an unattended flag.
    dry=cli(binary,env,fixture,['-D','--dry-run'],answer='y\n')
    assert 'Remove 2 folders' in dry.stdout,dry
    text_result(dry,fixture,policy,True);fixture.intact()
    real=cli(binary,env,fixture,['-D'],answer='y\n')
    assert 'Remove 2 folders' in real.stdout,real
    text_result(real,fixture,policy,False)
    (fixture.removed if policy=='required' else fixture.intact)()
    # Machine removal demands explicit -y; both machine formats checked on
    # independent disposable trees, dry-run first, then real confirmation.
    for mode in ('--json','--json-stream'):
        machine=Fixture(parent,'machine-'+mode[2:])
        missing=cli(binary,env,machine,[mode,'-D'])
        assert missing.returncode != 0,missing
        machine.intact()
        for preview in (True,False):
            result=cli(binary,env,machine,[mode,'-D','-y',*(['--dry-run'] if preview else [])])
            expected=policy=='required'
            assert (result.returncode==0)==expected,result
            rows_for(result,machine,mode=='--json-stream',expected)
            if expected: successful_recovery_notices(result,machine,preview)
            (machine.removed if expected and not preview else machine.intact)()
    evidence={'removal_policy':policy,'read_only_scan':'passed','human_cancel':'passed',
              'human_dry_run':'passed','human_confirm':'passed','json_modes':'passed',
              'outcome':'guarded-removal-fixtures-passed' if policy=='required' else 'unsupported-removal-refused',
              'obstructions':[{'outcome':'not-applicable-unsupported','recovery_observed':False}]}
    if policy=='required':
        kinds=('locked','readonly') if os.name=='nt' else ('fifo',)
        evidence['obstructions']=[obstruction(parent,binary,env,kind) for kind in kinds]
    print(json.dumps({'installed_product':evidence},sort_keys=True))
    return evidence


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('binary',type=Path)
    p.add_argument('--removal-policy',required=True,choices=POLICIES)
    a=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='slay-installed-product-',dir=os.environ.get('RUNNER_TEMP')) as tmp:
        base=Path(tmp)
        home=base/'home';home.mkdir()
        env=dict(os.environ,PATH=os.defpath, HOME=str(home),USERPROFILE=str(home),XDG_CONFIG_HOME=str(home),NO_COLOR='1')
        verify(a.binary.resolve(strict=True),base/'tests',a.removal_policy,env)
