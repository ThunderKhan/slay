"""Minimal POSIX PTY install-path confirmation. Only generated fixtures."""
import errno
import fcntl
import os
import pty
import select
import signal
import struct
import subprocess
import sys
from pathlib import Path
import termios
import time

from installed_product import Fixture, snapshot, SUCCESS_POLICIES, PRACTICAL_WARNING, PARTIAL_WARNING


def session(binary,fixture,policy,preview,env):
    # Configure the actual slave before launching Slay. Keep one reference so
    # restoration is observable even after the child closes its stdio.
    fd,slave=pty.openpty()
    fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack('HHHH',32,120,0,0))
    before=termios.tcgetattr(slave)
    args=[str(binary),'-d',str(fixture.root),'-t','node_modules','--include-sensitive','--no-stats','-s','path']
    if preview:
        args.append('--dry-run')
    status_in,status_out=os.pipe()
    release_in,release_out=os.pipe()
    pid=os.fork()
    if pid==0:
        try:
            os.close(fd)
            os.close(status_in)
            os.close(release_out)
            # This session leader stands in for the user's shell. It never
            # alters terminal flags. Darwin revokes the controlling terminal
            # when the session leader exits, even with another slave fd open.
            os.login_tty(slave)
            rc=subprocess.run(args,cwd=fixture.base,env=env).returncode
            os.write(status_out,struct.pack('i',rc))
            os.close(status_out)
            os.read(release_in,1)
            os._exit(0)
        except BaseException:
            os._exit(127)
    os.close(status_out)
    os.close(release_in)
    os.set_blocking(fd,False)

    def read_ready():
        try:
            return os.read(fd,16384)
        except BlockingIOError:
            return b''
        except OSError as exc:
            if exc.errno == errno.EIO:
                return b''
            raise

    def expect(key, predicate):
        if key:
            os.write(fd,key)
        data=b''
        until=time.monotonic()+8
        while time.monotonic()<until:
            if select.select([fd],[],[],.1)[0]:
                data+=read_ready()
                # Require the current full screen, not a stale result buffered
                # before the last clear. The two checks bound screen settling.
                latest=data.rsplit(b'\x1b[2J',1)[-1]
                if predicate(latest):
                    if not select.select([fd],[],[],.05)[0]:
                        return latest
        raise AssertionError((key,data[-800:]))

    try:
        expect(b'',lambda s:b'2 matches' in s and b'Scanning...' not in s)
        assert termios.tcgetattr(slave)!=before,'interactive mode never entered'
        expect(b'/zeta\r',lambda s:b'1 matches' in s and b'zeta' in s)
        if policy in SUCCESS_POLICIES:
            review=b'Dry run: 1 requested' if preview else b'Delete permanently: 1 requested'
            def review_ready(s):
                if review not in s or b'zeta' not in s: return False
                if policy == 'practical' and not preview:
                    return PRACTICAL_WARNING.encode() in s and PARTIAL_WARNING.encode() in s
                return PRACTICAL_WARNING.encode() not in s and PARTIAL_WARNING.encode() not in s
            expect(b' ',review_ready)
            expect(b'n',lambda s:b'Cancelled' in s)
            fixture.intact()
            expect(b' ',review_ready)
            outcome=b'Dry run: would delete 1 folder' if preview else b'Done: deleted 1 folder'
            expect(b'y',lambda s:outcome in s)
        else:
            # The installed scan-only product must refuse the request before
            # showing a review, both in live and preview modes. Never send
            # a confirmation in the unsupported fixture.
            refused=expect(b' ',lambda s:b'Could not remove: scan-only on this platform' in s and b'zeta' in s)
            assert b'Removal review' not in refused and b'y confirm' not in refused, refused
        if policy in SUCCESS_POLICIES and not preview:
            prefix=fixture.targets[1].relative_to(fixture.base).as_posix()
            expected={k:v for k,v in fixture.before.items() if k!=prefix and not k.startswith(prefix+'/')}
            assert snapshot(fixture.base)==expected,'interactive selected scope changed'
        else:
            fixture.intact()
        os.write(fd,b'q')
        # Keep consuming the final cursor/screen output while waiting for the
        # product's true exit status, not the status of the observing shell.
        until=time.monotonic()+8
        while time.monotonic()<until:
            ready,_,_=select.select([fd,status_in],[],[],.05)
            if fd in ready:
                read_ready()
            if status_in in ready:
                status=os.read(status_in,4)
                assert len(status)==4 and struct.unpack('i',status)[0]==0, ('product exit',status)
                break
        else:
            raise AssertionError('interactive process did not exit')
        assert termios.tcgetattr(slave)==before,'terminal mode not restored'
        os.write(release_out,b'x')
        until=time.monotonic()+3
        while time.monotonic()<until:
            found,status=os.waitpid(pid,os.WNOHANG)
            if found:
                pid=0
                assert os.waitstatus_to_exitcode(status)==0,'private PTY supervisor failed'
                break
            time.sleep(.025)
        assert pid==0,'private PTY supervisor did not exit'
    finally:
        os.close(status_in)
        os.close(release_out)
        # Never hold an unread PTY open while waiting for a failed process.
        os.close(fd)
        os.close(slave)
        if pid:
            try:
                os.killpg(pid,signal.SIGKILL)
            except ProcessLookupError:
                # The child may have failed before login_tty established its group.
                try:
                    os.kill(pid,signal.SIGKILL)
                except ProcessLookupError:
                    pass
            until=time.monotonic()+3
            while time.monotonic()<until:
                if os.waitpid(pid,os.WNOHANG)[0]:
                    break
                time.sleep(.025)
            else:
                raise RuntimeError('private PTY child did not terminate after closing terminal')


def verify(binary,parent,policy,env):
    parent = parent.resolve()
    parent.mkdir()
    for preview in (True,False):
        fixture=Fixture(parent,'pty-preview' if preview else 'pty-real')
        session(binary,fixture,policy,preview,env)
    if policy in SUCCESS_POLICIES:
        print(f'PASS installed POSIX PTY {policy} cancellation, explicit confirmation and terminal restoration')
    else:
        print('PASS installed POSIX PTY scan-only refusal in preview/live, fixture preservation and terminal restoration')
    if sys.platform == "darwin":
        # Linux exercises this suite in tests/terminal/check.py; also test the
        # installed native binary on Darwin without claiming Windows parity.
        script = Path(__file__).resolve().parents[1] / "terminal" / "input_fragments.py"
        subprocess.run([sys.executable, script, str(binary)], env=env,
                       check=True, timeout=30)
