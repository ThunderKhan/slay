"""Minimal POSIX PTY install-path confirmation. Only generated fixtures."""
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
    read_gate,write_gate=os.pipe()
    pid,fd=pty.fork()
    if pid==0:
        os.close(write_gate)
        if os.read(read_gate,1)!=b'x':
            os._exit(1)
        os.close(read_gate)
        os.chdir(fixture.base)
        args=[str(binary),'-d',str(fixture.root),'-t','node_modules','--include-sensitive','--no-stats','-s','path']
        if preview:
            args.append('--dry-run')
        os.execve(str(binary),args,env)
    os.close(read_gate)
    try:
        fcntl.ioctl(fd,termios.TIOCSWINSZ,struct.pack('HHHH',32,120,0,0))
        before=termios.tcgetattr(fd)
        os.write(write_gate,b'x')
    finally:
        os.close(write_gate)

    def expect(key, predicate):
        if key:
            os.write(fd,key)
        data=b''
        until=time.monotonic()+8
        while time.monotonic()<until:
            if select.select([fd],[],[],.1)[0]:
                data+=os.read(fd,16384)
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
            time.sleep(.05)
        assert pid==0,'interactive process did not exit'
        assert termios.tcgetattr(fd)==before,'terminal mode not restored'
    finally:
        if pid:
            try:
                os.kill(pid,signal.SIGKILL)
            except ProcessLookupError:
                pass
            os.waitpid(pid,0)
        os.close(fd)


def verify(binary,parent,policy,env):
    parent.mkdir()
    for preview in (True,False):
        fixture=Fixture(parent,'pty-preview' if preview else 'pty-real')
        session(binary,fixture,policy,preview,env)
    print('PASS installed POSIX PTY cancellation, explicit confirmation and terminal restoration')
