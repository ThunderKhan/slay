"""Minimal POSIX PTY install-path confirmation. Only generated fixtures."""
import errno
import fcntl
import os
import pty
import select
import signal
import struct
import termios
import time

from installed_product import Fixture, snapshot


def session(binary,fixture,policy,preview,env):
    # Configure the actual slave before launching Slay. Keep one reference so
    # restoration is observable even after the child closes its stdio.
    fd,slave=pty.openpty()
    fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack('HHHH',32,120,0,0))
    before=termios.tcgetattr(slave)
    args=[str(binary),'-d',str(fixture.root),'-t','node_modules','--include-sensitive','--no-stats','-s','path']
    if preview:
        args.append('--dry-run')
    pid=os.fork()
    if pid==0:
        try:
            os.close(fd)
            os.login_tty(slave)
            os.chdir(fixture.base)
            os.execve(str(binary),args,env)
        finally:
            os._exit(127)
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
        expect(b'/zeta\r',lambda s:b'1 matches' in s and b'zeta' in s)
        review=b'Dry run: 1 requested' if preview else b'Delete permanently: 1 requested'
        expect(b' ',lambda s:review in s and b'zeta' in s)
        expect(b'n',lambda s:b'Cancelled' in s)
        fixture.intact()
        expect(b' ',lambda s:review in s and b'zeta' in s)
        if policy=='required':
            outcome=b'Dry run: would delete 1 folder' if preview else b'Done: deleted 1 folder'
        else:
            outcome=b'1 failed'
        expect(b'y',lambda s:outcome in s)
        if policy=='required' and not preview:
            prefix=fixture.targets[1].relative_to(fixture.base).as_posix()
            expected={k:v for k,v in fixture.before.items() if k!=prefix and not k.startswith(prefix+'/')}
            assert snapshot(fixture.base)==expected,'interactive selected scope changed'
        else:
            fixture.intact()
        os.write(fd,b'q')
        until=time.monotonic()+8
        while time.monotonic()<until:
            found,status=os.waitpid(pid,os.WNOHANG)
            if found:
                pid=0
                assert os.waitstatus_to_exitcode(status)==0
                break
            # Darwin can wait for the final screen/cursor output to drain on
            # terminal restoration or close. Keep consuming it until exit.
            if select.select([fd],[],[],.05)[0]:
                read_ready()
        assert pid==0,'interactive process did not exit'
        assert termios.tcgetattr(slave)==before,'terminal mode not restored'
    finally:
        # Release the PTY before reaping: on Darwin, waiting with a full
        # terminal output queue and an open, unread master can block forever.
        os.close(fd)
        os.close(slave)
        if pid:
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
    parent.mkdir()
    for preview in (True,False):
        fixture=Fixture(parent,'pty-preview' if preview else 'pty-real')
        session(binary,fixture,policy,preview,env)
    print('PASS installed POSIX PTY cancellation, explicit confirmation and terminal restoration')
