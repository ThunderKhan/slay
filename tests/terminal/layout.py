"""Capture real Slay frames. All dates, paths, sizes and marks are from fixtures."""
import argparse
import os
from pathlib import Path
import re
import signal
import unicodedata
import tempfile
import termios
import time

from theme import CLEAR, SGR, last_frame, read_until, start


def fixture(root):
    entries = (("web/site","node_modules",3,2), ("web/site",".next",2,2),
               ("api",".venv",1,5), ("cli","target",2,12), ("docs","dist",1,7))
    for project,target,mb,days in entries:
        folder=root/project/target
        folder.mkdir(parents=True)
        payload=folder/"fixture.bin"
        payload.write_bytes(b"x"*(mb*1024*1024))
        stamp=time.time()-days*86400-120
        note=folder.parent/"README.txt"
        note.write_text("Synthetic fixture")
        for item in (note,payload):
            os.utime(item,(stamp,stamp))
    return entries


def verified(root,binary,size,mode,entries):
    h,w=size
    args=['--dry-run','-t','node_modules,.next,.venv,target,dist','-s','path']
    pid,fd,before=start(root,binary,args,mode,size=size,home=root.parent,locale='C.UTF-8' if mode=='truecolor' else 'C')
    try:
        def frame(key,expected):
            if key: os.write(fd,key)
            return last_frame(read_until(fd,expected))
        data=frame(None,b'Scan complete')
        # Navigate to the fourth real row and mark it; the artwork never fakes a selection.
        if h>=12:
            data=frame(b'\x1b[Hjjjt ',b'Selected: 1')
        plain=SGR.sub(b'',data.removeprefix(CLEAR))
        assert (b'Reclaim space on your terms.' in plain)==(w>=114 and h>=27)
        assert b'DRY RUN' in plain and b'5 matches' in plain, plain
        assert all(len(line.decode())<=w for line in plain.splitlines()), (size,plain)
        assert len(plain.splitlines())<=h,(size,plain)
        if mode=="no-color": assert not SGR.search(data)
        if w>=114 and h>=27:
            assert b'~/projects' in plain
            if mode=='truecolor':
                assert '╭─'.encode() in plain and '△'.encode() in plain and '⣴'.encode() in plain
                ink=b'\x1b[1;38;2;230;57;78;48;2;18;17;19m'
                hero_rows=data.split(b'\r\n')[:11]
                assert all(ink in hero_rows[i] for i in (3,4,5,6)), "missing blade streaks"
                assert '♦'.encode() in hero_rows[6] and '•'.encode() in hero_rows[8]
            else:
                assert b'+-----' in plain and b'[!] Review before removal.' in plain and plain.isascii()
        if h < 9: assert b"q quit" in plain, plain
        if w >= 74 and h >= 12:
            assert all(s in plain for s in (b'NAME',b'PROJECT',b'SIZE',b'LAST ACTIVE',b'days ago',b'9 MB measured'))
        if h>=20:
            assert b'> [x]' in plain and b'  [ ]' in plain
        os.write(fd,b'q')
        read_until(fd,b'\x1b[?1049l')
        _,status=os.waitpid(pid,0)
        pid=0
        assert os.waitstatus_to_exitcode(status)==0
        assert termios.tcgetattr(fd)==before
        for project,target,mb,_ in entries:
            assert (root/project/target/"fixture.bin").stat().st_size==mb*1024*1024
        return data
    finally:
        if pid:
            try: os.kill(pid,signal.SIGKILL)
            except ProcessLookupError: pass
            os.waitpid(pid,0)
        os.close(fd)


def unicode_columns(binary):
    # Interpret only the trusted HPA instructions in a column-alignment probe.
    def columns(line):
        col=0
        at={}
        for token in re.split(r"(\x1b\[\d+G)",line):
            if token.startswith("\x1b["):
                col=int(token[2:-1])-1
                continue
            for char in token:
                at[col]=char
                if not unicodedata.combining(char):
                    col+=2 if unicodedata.east_asian_width(char) in ("W","F") else 1
        return at
    with tempfile.TemporaryDirectory(prefix="slay-unicode-") as raw:
        root=Path(raw)
        for proj,name in [("café","上海"),("cafe\u0301","東京")]:
            leaf=root/proj/name
            leaf.mkdir(parents=True)
            (leaf/"sentinel").write_text("intact")
        pid,fd,before=start(root,binary,["--dry-run","--no-stats","-s","path","-t","上海,東京"],"no-color")
        try:
            rows=last_frame(read_until(fd,b"Scan complete")).removeprefix(CLEAR).decode().splitlines()
            header=next(line for line in rows if "LAST ACTIVE" in line)
            for row in [r for r in rows if "[ ]" in r]:
                at=columns(row)
                assert at[header.index("PROJECT")]=="c", row
                assert at[header.index("SIZE")]=="u" and at[header.index("LAST ACTIVE")]=="u", row
            assert sum("[ ]" in r for r in rows)==2,rows
            os.write(fd,b"q")
            read_until(fd,b"\x1b[?1049l")
            _,status=os.waitpid(pid,0)
            pid=0
            assert os.waitstatus_to_exitcode(status)==0 and termios.tcgetattr(fd)==before
            assert all(p.read_text()=="intact" for p in root.glob("*/*/sentinel"))
        finally:
            if pid:
                try: os.kill(pid,signal.SIGKILL)
                except ProcessLookupError: pass
                os.waitpid(pid,0)
            os.close(fd)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('binary',type=Path)
    parser.add_argument('--capture-dir',type=Path,help='existing output directory for verified .ansi files')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='slay-layout-') as tmp:
        root=Path(tmp)/'projects'
        root.mkdir()
        entries=fixture(root)
        for dim,mode in [((40,120),'truecolor'),((34,114),'no-color'),((24,80),'truecolor'),((18,55),'no-color'),((8,36),'no-color')]:
            data=verified(root,args.binary.resolve(),dim,mode,entries)
            if args.capture_dir:
                (args.capture_dir/f'slay-{dim[1]}x{dim[0]}.ansi').write_bytes(data)
            print(f'PASS {dim[1]}x{dim[0]} {mode}: real bounded frame, mode, entry count, restoration, sentinels')
    unicode_columns(args.binary.resolve())
    print("PASS native Unicode wide and combining project/size/age columns")
