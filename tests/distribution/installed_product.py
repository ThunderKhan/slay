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
import shutil
import stat
import subprocess
import sys
import tempfile

POLICIES = ('required', 'practical', 'refused')
SUCCESS_POLICIES = ('required', 'practical')
PRACTICAL_WARNING = 'Path-based deletion: no guaranteed recovery.'
PARTIAL_WARNING = 'Failure may leave partial changes.'
MARKER = b'installed-product candidate\0\xff'
OUTSIDE = b'outside scan root: preserved'
SIBLING = b'ordinary source: preserved'


def validate_policy(policy):
    if not __debug__:
        raise RuntimeError('Do not run the disposable removal acceptance harness with Python -O')
    if sys.platform not in ('linux','darwin','win32'):
        raise ValueError(f'Unsupported native acceptance host: {sys.platform!r}')
    expected = 'required' if sys.platform == 'linux' else 'practical'
    if policy not in (expected,'refused'):
        raise ValueError(f'Expected {expected!r} or explicit refused test policy on this host, got {policy!r}')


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
        info = path.lstat()
        # Synthetic link names are inventory leaves, never traversal roots.
        link = stat.S_ISLNK(info.st_mode)
        junction = os.name == 'nt' and os.path.isjunction(path)
        if getattr(info, 'st_file_attributes', 0) & 0x400 and not (link or junction):
            raise AssertionError(f'unexpected reparse tag in fixture: {path.name}')
        kind = 'link' if link or junction else plain_kind(path)
        rel = path.relative_to(root).as_posix()
        assert len(result) < 100, 'fixture inventory exceeded its bound'
        if kind == 'directory':
            result[rel] = (kind, None)
            work.extend(path.iterdir())
        elif kind == 'file':
            assert path.stat().st_size < 8192, 'unexpected fixture bytes'
            result[rel] = (kind, path.read_bytes())
        elif kind == 'link':
            result[rel] = (kind, os.readlink(path))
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

    def removed(self, targets=None):
        expected = dict(self.before)
        for target in self.targets if targets is None else targets:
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


def native_path(path):
    native=os.path.normcase(os.path.abspath(path))
    # Accept the same drive-absolute Windows path with a verbatim prefix;
    # don't normalize arbitrary device names or follow user-provided links.
    if os.name=="nt" and native.startswith('\\\\?\\') and re.match(r'^\\\\\?\\[a-z]:\\',native):
        native=native[4:]
    return native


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
    assert {native_path(row['path']) for row in rows} == {native_path(p) for p in fixture.targets}, rows
    for row in rows:
        assert row['size'] is None and row['projectModificationTime'] is None, row
        assert isinstance(row['riskAnalysis']['isSensitive'],bool), row
        if expected_success is None:
            assert 'deletion' not in row, row
        else:
            expected = expected_success if isinstance(expected_success, bool) else expected_success[native_path(row['path'])]
            assert row['deletion']['success'] is expected, row
            if not expected:
                assert isinstance(row['deletion']['error'],str) and row['deletion']['error'],row
    return rows


def successful_recovery_notices(result,fixture,preview):
    # A staged guard may announce its quarantine location before the first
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
    if policy in SUCCESS_POLICIES:
        assert result.returncode == 0 and f'{action} {count} folder' in result.stdout, result
        assert 'failed' not in result.stdout, result
        if policy == 'practical':
            expected = [] if preview else [PRACTICAL_WARNING+' '+PARTIAL_WARNING]
            assert result.stderr.splitlines() == expected, result
            assert not stages(fixture), 'path-based removal unexpectedly staged a candidate'
        else:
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



def directory_link(link, referent, env):
    """Create a verified name-only directory link inside our fixture."""
    if os.name == 'nt':
        shell = shutil.which('powershell.exe')
        assert shell, 'Windows PowerShell is required for the junction fixture'
        script = ("$ErrorActionPreference='Stop'; "
                  "New-Item -ItemType Junction -Path $env:SLAY_TEST_LINK "
                  "-Target $env:SLAY_TEST_TARGET | Out-Null")
        subprocess.run([shell, '-NoProfile', '-NonInteractive', '-Command', script],
                       env=dict(env, SLAY_TEST_LINK=str(link), SLAY_TEST_TARGET=str(referent)),
                       check=True, timeout=20)
        assert os.path.isjunction(link)
        return 'junction'
    link.symlink_to(referent, target_is_directory=True)
    assert link.is_symlink()
    return 'directory-symlink'


def identity(path):
    info = path.lstat()
    return (info.st_dev, info.st_ino, info.st_mode)


def practical_cases(binary, parent, env):
    # The entire fixture, including the link referents, is generated. The
    # scanner must not authorize skipped/recovery paths, nor follow a link
    # outside its explicitly selected target. Removing a known descendant
    # link name is allowed; the referent's name, identity and bytes survive.
    fixture = Fixture(parent, 'practical-namespace')
    outside_dir = fixture.base/'outside directory'
    outside_candidate = outside_dir/'node_modules'
    outside_candidate.mkdir(parents=True)
    outside_marker = outside_candidate/'outside marker'
    outside_marker.write_bytes(OUTSIDE)
    outside_child = outside_dir/'ordinary subproject'/'node_modules'
    outside_child.mkdir(parents=True)
    child_marker = outside_child/'outside child marker'
    child_marker.write_bytes(OUTSIDE)
    outside_id = identity(outside_marker)
    child_id = identity(child_marker)
    sentinel_id = identity(fixture.outside)
    target = fixture.targets[0]
    kind = directory_link(target/'nested'/'outside-dir-link', outside_dir, env)
    if os.name != 'nt':
        (target/'outside-file-link').symlink_to(fixture.outside)
        (target/'dangling-link').symlink_to(fixture.base/'missing fixture referent')
    baseline_links = fixture.outside.stat().st_nlink
    os.link(fixture.outside, target/'outside-hardlink')
    assert fixture.outside.stat().st_nlink == baseline_links+1
    recovery = fixture.root/('.slay-'+'0123456789abcdef'*2)/'node_modules'
    excluded = fixture.root/'excluded'/'node_modules'
    for extra in (recovery, excluded):
        extra.mkdir(parents=True)
        (extra/'keep.bin').write_bytes(MARKER)
    protected_ids = {p:identity(p) for p in (recovery,recovery/'keep.bin',excluded,excluded/'keep.bin')}
    fixture.before = snapshot(fixture.base)
    args = ['--json','-E','excluded','--no-ignore-default']
    read = cli(binary,env,fixture,args)
    assert read.returncode == 0, read
    rows_for(read,fixture,False);fixture.intact()
    for preview in (True, False):
        result = cli(binary,env,fixture,[*args,'-D','-y',*(['--dry-run'] if preview else [])])
        assert result.returncode == 0 and not result.stderr.strip(), result
        rows_for(result,fixture,False,True)
        (fixture.intact if preview else fixture.removed)()
        assert identity(outside_marker) == outside_id and outside_marker.read_bytes() == OUTSIDE
        assert identity(child_marker) == child_id and child_marker.read_bytes() == OUTSIDE
        assert identity(fixture.outside) == sentinel_id
        assert fixture.outside.stat().st_nlink == baseline_links+int(preview)
        assert all(identity(p)==original for p,original in protected_ids.items())
        assert not stages(fixture)
    assert not (fixture.base/'missing fixture referent').exists()

    # A scan-root alias is different from a descendant link name. It must
    # not grant deletion authority, even though this referent too is synthetic.
    alias = fixture.root/'root alias'
    assert directory_link(alias,outside_dir,env) == kind
    after = snapshot(fixture.base)
    alias_id = identity(alias)
    # A final symlink/reparse is normally refused at root lstat. An ordinary
    # directory under an aliased ancestor can pass that check, so require
    # exact raw-root validation before resolution/authorization as well.
    alias_child = alias/'ordinary subproject'
    assert plain_kind(alias_child) == 'directory'
    assert identity(alias_child/'node_modules'/'outside child marker') == child_id
    for scan_root in (alias,alias_child):
        for mode in ('--json','--json-stream'):
            for preview in (True,False):
                result = subprocess.run([binary,'-d',str(scan_root),'-t','node_modules',
                                         '--no-stats','--include-sensitive',mode,'-D','-y',
                                         *(['--dry-run'] if preview else [])],
                                        cwd=fixture.base,env=env,capture_output=True,
                                        encoding='utf-8',timeout=20)
                assert result.returncode != 0 and not result.stdout.strip(), result
                diagnostic = json.loads(result.stderr)
                assert diagnostic['version'] == 1 and diagnostic['error'] is True, result
                if scan_root == alias_child:
                    assert diagnostic['message'] == 'Removal refused: unverified scan root; choose an ordinary directory path.',result
                assert snapshot(fixture.base) == after
                assert identity(outside_marker) == outside_id and identity(alias) == alias_id
                assert identity(child_marker) == child_id

    # HOME/USERPROFILE are replaced in the child environment only. These
    # are ordinary test-created candidate directories, never real user paths.
    protected = Fixture(parent,'practical-protected-home',count=1)
    item = protected.targets[0]
    protected_ids = {p:identity(p) for p in (item,item/'keep.bin')}
    for home in (item,item/'nested'):
        child_env = dict(env,HOME=str(home),USERPROFILE=str(home))
        for preview in (True,False):
            result = cli(binary,child_env,protected,['--json','-D','-y',
                                                     *(['--dry-run'] if preview else [])])
            assert result.returncode != 0,result
            rows_for(result,protected,False,False);protected.intact()
            assert all(identity(p)==original for p,original in protected_ids.items())
            assert not stages(protected)

    # Partial batch, not a within-candidate interruption. One target is
    # explicitly protected by the generated HOME; successful removal of the
    # other and per-item false/nonzero must both be reported truthfully.
    for mode in ('--json','--json-stream'):
        mixed = Fixture(parent,'practical-mixed-'+mode[2:])
        allowed,blocked = mixed.targets
        blocked_ids = {p:identity(p) for p in (blocked,blocked/'keep.bin')}
        child_env = dict(env,HOME=str(blocked),USERPROFILE=str(blocked))
        expected = {native_path(allowed):True,native_path(blocked):False}
        for preview in (True,False):
            result = cli(binary,child_env,mixed,[mode,'-D','-y',*(['--dry-run'] if preview else [])])
            assert result.returncode != 0,result
            rows_for(result,mixed,mode=='--json-stream',expected)
            if preview: mixed.intact()
            else: mixed.removed([allowed])
            assert all(identity(p)==original for p,original in blocked_ids.items())
            assert not stages(mixed)
    return {'descendant_link':kind+' name removed; outside identity and bytes preserved',
            'descendant_file_symlinks':'removed without traversal' if os.name != 'nt' else 'not in this installed fixture',
            'hardlink':'one name removed; outside identity, bytes and remaining count preserved',
            'reserved_recovery_and_explicit_exclusion':'preserved during approved cleanup',
            'aliased_scan_root':'final link and ordinary descendant of aliased ancestor refused and preserved in both machine modes',
            'synthetic_home_equal_or_ancestor':'refused in preview and live',
            'mixed_batch':'success and failure per item in both machine modes; no overall success',
            'within_candidate_interruption':'not simulated; partial cleanup may be possible',
            'recovery_observed':False}


def practical_obstruction(parent,binary,env,kind):
    fixture = Fixture(parent,'practical-obstruction-'+kind,count=1)
    marker = fixture.targets[0]/'keep.bin'
    if kind=='locked':
        context=deny_delete(marker)
        detail='Win32 retained read handle denies delete sharing'
    elif kind=='readonly':
        marker.chmod(stat.S_IREAD)
        assert marker.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_READONLY
        context=contextlib.nullcontext()
        detail='Windows read-only ordinary marker'
    else:
        assert kind=='fifo'
        os.mkfifo(fixture.targets[0]/'special-fifo',0o600)
        fixture.before=snapshot(fixture.base)
        context=contextlib.nullcontext()
        detail='disposable FIFO'
    original_identity = identity(marker)
    try:
        with context:
            for preview in (True,False):
                result=cli(binary,env,fixture,['--json','-D','-y',*(['--dry-run'] if preview else [])])
                assert result.returncode != 0,result
                rows_for(result,fixture,False,False)
                fixture.intact()
                assert identity(marker) == original_identity and not stages(fixture)
        if kind=='readonly':
            assert marker.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_READONLY
    finally:
        # Restore only our generated marker's attribute for fixture cleanup.
        if kind=='readonly' and marker.is_file():
            marker.chmod(stat.S_IREAD|stat.S_IWRITE)
    return {'obstruction':detail,'outcome':'refused-before-mutation',
            'preview_and_live':'failed with exact fixture preservation','recovery_observed':False}


def verify(binary,parent,policy,env):
    validate_policy(policy)
    parent = parent.resolve()
    parent.mkdir()  # dedicated, never reused
    # Read-only scan and destructive-intent cancellation are distinct tests.
    fixture = Fixture(parent,'read-and-confirm')
    for mode in ('--json','--json-stream'):
        result=cli(binary,env,fixture,[mode]);assert result.returncode == 0,result
        rows_for(result,fixture,mode=='--json-stream');fixture.intact()
    cancelled=cli(binary,env,fixture,['-D'],answer='n\n')
    assert cancelled.returncode == 0 and 'Remove 2 folders' in cancelled.stdout and 'Cancelled.' in cancelled.stdout,cancelled
    fixture.intact()
    if policy == 'practical':
        assert cancelled.stderr.splitlines() == [PRACTICAL_WARNING+' '+PARTIAL_WARNING], cancelled
    # Observe actual confirmation, not simply an unattended flag.
    dry=cli(binary,env,fixture,['-D','--dry-run'],answer='y\n')
    assert 'Remove 2 folders' in dry.stdout,dry
    text_result(dry,fixture,policy,True);fixture.intact()
    real=cli(binary,env,fixture,['-D'],answer='y\n')
    assert 'Remove 2 folders' in real.stdout,real
    text_result(real,fixture,policy,False)
    (fixture.removed if policy in SUCCESS_POLICIES else fixture.intact)()
    # Machine removal demands explicit -y; both machine formats checked on
    # independent disposable trees, dry-run first, then real confirmation.
    for mode in ('--json','--json-stream'):
        machine=Fixture(parent,'machine-'+mode[2:])
        missing=cli(binary,env,machine,[mode,'-D'])
        assert missing.returncode != 0,missing
        machine.intact()
        for preview in (True,False):
            result=cli(binary,env,machine,[mode,'-D','-y',*(['--dry-run'] if preview else [])])
            expected=policy in SUCCESS_POLICIES
            assert (result.returncode==0)==expected,result
            rows_for(result,machine,mode=='--json-stream',expected)
            if policy == 'required':
                successful_recovery_notices(result,machine,preview)
            elif policy == 'practical':
                assert not result.stderr.splitlines(), result
                assert not stages(machine), 'path-based removal unexpectedly staged a candidate'
            (machine.removed if expected and not preview else machine.intact)()
    evidence={'removal_policy':policy,'read_only_scan':'passed','human_cancel':'passed',
              'human_dry_run':'passed','human_confirm':'passed','json_modes':'passed',
              'outcome':{'required':'guarded-removal-fixtures-passed',
                         'practical':'practical-removal-fixtures-passed',
                         'refused':'unsupported-removal-refused'}[policy],
              'obstructions':[{'outcome':'not-applicable-unsupported','recovery_observed':False}]}
    if policy=='required':
        evidence['obstructions']=[obstruction(parent,binary,env,'fifo')]
    elif policy == 'practical':
        evidence['practical_scope'] = practical_cases(binary,parent,env)
        kinds=('locked','readonly') if os.name=='nt' else ('fifo',)
        evidence['obstructions']=[practical_obstruction(parent,binary,env,kind) for kind in kinds]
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
