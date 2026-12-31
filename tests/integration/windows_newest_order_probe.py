"""Build an isolated read-only Windows raw directory listing probe."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

PACKAGE = '''Package {
    name: "order_probe"
    entry: "order_probe.main"
    toolchain: "0.0.26"
    ffi: Ffi {}
}
'''
MAIN = r'''namespace order_probe

pub fn main() needs { std.sys.Env, std.sys.Stdio, std.os.Libc } fails { std.sys.IoError, std.os.Errno } {
    let args = std.os.args()
    assert args.len() == 1
    let dir = std.os.DirFd.open_dir_nofollow(args[0])?
    defer dir.close_quiet()
    let names = Vec.new<str>()
    for entry in dir.list_dir()? { names.push(std.json.encode(entry.name)) }
    let joined = std.text.join(names, ",")
    std.sys.Stdio.write_out("[$joined]\n")?
}
'''

if __name__ == "__main__":
    assert os.name == "nt", "requires native Windows"
    runner = Path(os.environ["RUNNER_TEMP"]).resolve()
    output = Path(sys.argv[1]).resolve()
    assert output.parent == runner and not output.exists()
    with tempfile.TemporaryDirectory(prefix="slay-order-proof-", dir=runner) as td:
        source = Path(td)
        (source / "package.blood").write_text(PACKAGE, encoding="utf-8")
        (source / "main.blood").write_text(MAIN, encoding="utf-8")
        subprocess.run(["blood", "build", "--frozen", "-o", str(output)],
                       cwd=source, timeout=300, check=True)
