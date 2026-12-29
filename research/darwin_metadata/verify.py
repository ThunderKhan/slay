"""Run only the dedicated, non-production executable in a fresh private tree."""
from pathlib import Path
import subprocess
import tempfile
import sys

exe = Path(sys.argv[1]).resolve(strict=True)
with tempfile.TemporaryDirectory(prefix="slay-darwin-proof-") as tmp:
    result = subprocess.run([str(exe)], cwd=tmp, capture_output=True, text=True, timeout=90)
    print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")
    assert result.returncode == 0
    assert "PASS real independent physical volume identity" in result.stdout
    assert "PASS Darwin metadata-only staging, restoration and no-follow fixture" in result.stdout
    roots = list(Path(tmp).iterdir())
    assert len(roots) == 1
    root = roots[0]
    assert root.is_dir() and not root.is_symlink()
    assert root.name.startswith("slay-darwin-proof-")
    assert (root / "outside/keep").read_text() == "outside"
    assert (root / ".stage/interrupted/latest").read_text() == "latest"
    assert not (root / ".stage/leaf-interrupted").exists()
    assert (root / "leaf").is_fifo() and not (root / "leaf").is_symlink()
    assert (root / "special-cache/fifo").is_fifo() and not (root / "special-cache/fifo").is_symlink()
    assert (root / "restore-source").read_text() == "newer"
    assert (root / ".stage/restore-pending").read_text() == "original"
    assert (root / "unsupported-cache/keep").read_text() == "keep"
    assert (root / "unsupported-cache/unsupported\\name").read_text() == "special name"
    assert (root / "saved-leaf").read_text() == "old leaf"
    assert (root / "parent/child/keep").read_text() == "ancestor guard"
    assert (root / "saved/replacement").read_text() == "replacement"
    assert (root / "original/old").read_text() == "old"
    assert not (root / "cache").exists()
    assert not list((root / ".stage").glob("dir-*"))
    assert not (root / ".stage/pending").exists()
    assert {p.name for p in (root / ".stage").iterdir()} == {"interrupted", "restore-pending"}
    assert (root / "alias").is_symlink()
print("PASS post-run containment and preserved replacements")
