"""Choose conservative CI scopes from the actual checked-out Git revision.

Only known website-only paths may skip the core job. Unknown paths,
CI changes, incomplete history, and manual runs check every area.
"""
import os
import re
import subprocess
import sys
import unittest

CORE_PREFIXES = (
    b"adapter/", b"completions/", b"docs/", b"tests/", b"tools/", b".agents/",
)
CORE_FILES = {
    b"AGENTS.md", b"ENGINEERING.md", b"LICENSE", b"README.md", b"STATE.md",
    b"package.lock", b"i.sh", b"i.ps1",
}
# Rehearse the pinned historical source installer independently of the latest
# native product. A website-only text/layout change still gets its smoke tests.
PREVIEW_FILES = {
    b"i.sh", b"i.ps1", b"tools/preview_install.py", b"docs/PREVIEW_INSTALL.md",
    b"tests/distribution/preview_commands.py", b"tests/distribution/short_preview_commands.py",
    b"website/src/components/install.tsx", b"website/tests/browser-smoke.py",
}
ALL = (True, True, True)


def classify(paths):
    core = website = preview = False
    for path in paths:
        preview |= path in PREVIEW_FILES
        if path.startswith(b"website/"):
            website = True
        elif (
            path in CORE_FILES
            or (b"/" not in path and path.endswith(b".blood"))
            or path.startswith(CORE_PREFIXES)
        ):
            core = True
        else:
            # This includes .github/, root build configuration and newly
            # introduced shared directories not reviewed for independence.
            return ALL
    return (core, website, preview) if core or website else ALL


def git(*args):
    return subprocess.check_output(["git", *args])


def determine_scope(event, base, head, run_git=git):
    sha = r"[0-9a-fA-F]{40}"
    if not re.fullmatch(sha, head):
        raise ValueError("Expected an exact GitHub workflow head commit")
    # A wrong checkout must not produce an apparently verified result.
    if run_git("rev-parse", "HEAD").strip().lower() != head.encode("ascii").lower():
        raise ValueError("Checked-out commit does not match the workflow head")
    if event not in ("pull_request", "push", "merge_group"):
        return ALL
    if not re.fullmatch(sha, base) or base == "0" * 40:
        return ALL
    try:
        # Compare the base with the actual test-merge/push checkout. Treat
        # nonancestor bases, unavailable history and diff failures as all.
        run_git("merge-base", "--is-ancestor", base, head)
        raw = run_git("diff", "--name-only", "-z", "--no-renames", base, head, "--")
    except (OSError, subprocess.CalledProcessError):
        return ALL
    # Git's NUL-delimited byte paths safely retain whitespace and newline
    # names. --no-renames reports both endpoints of cross-scope moves.
    if not raw or not raw.endswith(b"\0"):
        return ALL
    return classify(raw[:-1].split(b"\0"))


class ScopeTests(unittest.TestCase):
    BASE = "a" * 40
    HEAD = "b" * 40

    def simulated_git(self, data, error=False, wrong_checkout=False):
        def call(*args):
            if args == ("rev-parse", "HEAD"):
                return (self.BASE if wrong_checkout else self.HEAD).encode() + b"\n"
            if args == ("merge-base", "--is-ancestor", self.BASE, self.HEAD):
                if error:
                    raise subprocess.CalledProcessError(1, ["git", *args])
                return b""
            if args == ("diff", "--name-only", "-z", "--no-renames", self.BASE, self.HEAD, "--"):
                return data
            self.fail(f"Unexpected git invocation: {args}")
        return call

    def test_routing(self):
        for paths, expected in (
            ([b"website/src/app/page.tsx"], (False, True, False)),
            ([b"website/odd\nname.txt"], (False, True, False)),
            ([b"main.blood", b"adapter/index.ts"], (True, False, False)),
            ([b"tests/removal/check.py"], (True, False, False)),
            ([b"docs/DISTRIBUTION.md", b"LICENSE"], (True, False, False)),
            ([b"website/package.json", b"package.lock"], (True, True, False)),
            ([b"website/moved-file", b"tools/moved-file"], (True, True, False)),
            ([b".github/workflows/verify.yml"], ALL),
            ([b"new-shared-config.toml"], ALL),
            ([b"i.sh"], (True, False, True)),
            ([b"i.ps1", b"tools/preview_install.py"], (True, False, True)),
            ([b"tests/distribution/short_preview_commands.py"], (True, False, True)),
            ([b"website/src/components/install.tsx"], (False, True, True)),
            ([b"website/public/art.svg"], (False, True, False)),
            ([], ALL),
        ):
            with self.subTest(paths=paths):
                self.assertEqual(classify(paths), expected)

    def test_scope_on_actual_checkout(self):
        for event in ("pull_request", "push", "merge_group"):
            self.assertEqual(determine_scope(event, self.BASE, self.HEAD,
                             self.simulated_git(b"website/deleted\0")), (False, True, False))
        self.assertEqual(determine_scope("pull_request", self.BASE, self.HEAD,
                         self.simulated_git(b"website/old\0adapter/new\0")), (True, True, False))

    def test_conservative_fallback(self):
        for event, base in (("workflow_dispatch", self.BASE), ("push", "0" * 40),
                            ("pull_request", ""), ("merge_group", "not-a-sha")):
            self.assertEqual(determine_scope(event, base, self.HEAD,
                             self.simulated_git(b"website/changed\0")), ALL)
        self.assertEqual(determine_scope("push", self.BASE, self.HEAD,
                         self.simulated_git(b"website/changed\0", error=True)), ALL)
        for data in (b"", b"website/nonterminated"):
            self.assertEqual(determine_scope("push", self.BASE, self.HEAD,
                             self.simulated_git(data)), ALL)

    def test_wrong_checkout_fails(self):
        with self.assertRaises(ValueError):
            determine_scope("pull_request", self.BASE, self.HEAD,
                            self.simulated_git(b"website/changed\0", wrong_checkout=True))


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        unittest.main(argv=[sys.argv[0]])
    elif len(sys.argv) == 1:
        core, website, preview = determine_scope(
            os.environ["GITHUB_EVENT_NAME"], os.environ.get("BASE_SHA", ""),
            os.environ["GITHUB_SHA"],
        )
        print(f"core={str(core).lower()}")
        print(f"website={str(website).lower()}")
        print(f"preview={str(preview).lower()}")
    else:
        raise SystemExit("Usage: ci_scope.py [--self-test]")
