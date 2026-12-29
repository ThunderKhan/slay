"""Guard rejects a malformed directory entry before any mutation (Linux only)."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile

assert sys.platform.startswith("linux"), "native Linux fixture required"
exe = Path(sys.argv[1]).resolve(strict=True)
with tempfile.TemporaryDirectory(prefix="slay-raw-name-") as tmp:
    root = Path(tmp) / "work"
    target = root / "app/node_modules"
    nested = target / "nested"
    nested.mkdir(parents=True)
    regular = target / "keep"
    regular.write_bytes(b"valid marker")
    invalid = os.fsencode(nested) + b"/\xff-invalid-utf8"
    with open(invalid, "xb") as handle:
        handle.write(b"invalid-name marker\x00\xff")
    outside = Path(tmp) / "outside"
    outside.write_bytes(b"outside marker")
    (target / "outside-link").symlink_to(outside)
    before = sorted(os.listdir(os.fsencode(nested)))
    command = [str(exe), "-D", "-y", "-t", "node_modules", "--no-stats"]
    env = dict(os.environ, HOME=tmp)
    cases = {'dry': (True,), 'real': (False,)}[sys.argv[2]] if len(sys.argv) > 2 else (True, False)
    for preview in cases:
        args = command + (["--dry-run"] if preview else [])
        result = subprocess.run(args, cwd=root, env=env, text=True,
                                capture_output=True, timeout=15)
        stage = list(target.parent.glob(".slay-*"))
        if not target.is_dir() or stage:
            raise AssertionError(
                f"preflight moved the original fixture or created staging: "
                f"preview={preview}, exit={result.returncode}, stage_count={len(stage)}"
            )
        assert result.returncode != 0, (
            f"malformed name was not refused before removal: preview={preview}, "
            f"stdout={result.stdout!r}, stderr={result.stderr!r}"
        )
        assert regular.read_bytes() == b"valid marker"
        with open(invalid, "rb") as handle:
            assert handle.read() == b"invalid-name marker\x00\xff"
        assert sorted(os.listdir(os.fsencode(nested))) == before
        assert (target / "outside-link").is_symlink()
        assert outside.read_bytes() == b"outside marker"
    if len(sys.argv) == 2:
        bridge = subprocess.run([str(exe), "--internal-v1", "remove", str(target)],
                                cwd=root, env=env, text=True,
                                capture_output=True, timeout=15)
        assert bridge.returncode == 0 and bridge.stdout.strip() == "false", bridge
        assert regular.read_bytes() == b"valid marker"
        with open(invalid, "rb") as handle:
            assert handle.read() == b"invalid-name marker\x00\xff"
        assert sorted(os.listdir(os.fsencode(nested))) == before
        assert not list(target.parent.glob(".slay-*"))
        assert outside.read_bytes() == b"outside marker"

        # More than one 8 KiB raw-dirent chunk; every valid Unicode and long
        # component must still pass preview and actual guarded removal.
        good = root / "valid/node_modules"
        good.mkdir(parents=True)
        names = [f"{index:04d}-" + "x" * 75 + "-नमस्ते-雪" for index in range(400)]
        for name in names:
            (good / name).write_bytes(b"positive")
        dry = subprocess.run(command + ["-d", str(good.parent), "--dry-run"],
                             cwd=root, env=env, text=True, capture_output=True, timeout=15)
        assert dry.returncode == 0 and "would delete 1 folder" in dry.stdout, dry
        assert sorted(p.name for p in good.iterdir()) == sorted(names)
        real = subprocess.run(command + ["-d", str(good.parent)],
                              cwd=root, env=env, text=True, capture_output=True, timeout=15)
        assert real.returncode == 0 and not good.exists(), real
        assert outside.read_bytes() == b"outside marker"
        assert not list(good.parent.glob(".slay-*"))
print("PASS malformed raw-name dry-run and real refusal with all fixture bytes preserved")
if len(sys.argv) == 2:
    print("PASS direct adapter refusal and 400 valid Unicode names across raw cursor chunks")
