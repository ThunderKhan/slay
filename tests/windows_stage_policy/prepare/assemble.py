"""Select the pinned staging helpers only; never run their original exercise entrypoint."""
from pathlib import Path
import sys

src, dst = (Path(v).resolve(strict=True) for v in sys.argv[1:])
if any(dst.iterdir()):
    raise RuntimeError("expected fresh empty build directory")
for name in ["package.blood", "probe.blood", "recursive.blood", "recursive_fixture.blood"]:
    text=(src/name).read_text(encoding="utf-8")
    if name=="probe.blood":
        marker="\npub fn main()"
        if text.count(marker)!=1:
            raise RuntimeError("unexpected pinned fixture entrypoint")
        text=text.partition(marker)[0]+"\n"
    (dst/name).write_text(text,encoding="utf-8")
(dst/"recovery.blood").write_bytes(Path(__file__).with_name("recovery.blood").read_bytes())
