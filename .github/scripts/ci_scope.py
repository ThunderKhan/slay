"""Choose conservative CI scopes from the actual checked-out Git revision.

Only known website-only paths may skip the core job. Unknown paths,
CI changes, incomplete history, and manual runs check both areas.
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
    b"package.lock",
}
BOTH = (True, True)


def classify(paths):
    core = website = False
    for path in paths:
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
            return BOTH
    return (core, website) if core or website else BOTH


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
        return BOTH
    if not re.fullmatch(sha, base) or base == "0" * 40:
        return BOTH
    try:
        # Compare the base with the actual test-merge/push checkout. Treat
        # nonancestor bases, unavailable history and diff failures as all.
        run_git("merge-base", "--is-ancestor", base, head)
        raw = run_git("diff", "--name-only", "-z", "--no-renames", base, head, "--")
    except (OSError, subprocess.CalledProcessError):
        return BOTH
    # Git's NUL-delimited byte paths safely retain whitespace and newline
    # names. --no-renames reports both endpoints of cross-scope moves.
    if not raw or not raw.endswith(b"\0"):
        return BOTH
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
            ([b"website/src/app/page.tsx"], (False, True)),
            ([b"website/odd\nname.txt"], (False, True)),
            ([b"main.blood", b"adapter/index.ts"], (True, False)),
            ([b"tests/removal/check.py"], (True, False)),
            ([b"docs/DISTRIBUTION.md", b"LICENSE"], (True, False)),
            ([b"website/package.json", b"package.lock"], BOTH),
            ([b"website/moved-file", b"tools/moved-file"], BOTH),
            ([b".github/workflows/verify.yml"], BOTH),
            ([b"new-shared-config.toml"], BOTH),
            ([], BOTH),
        ):
            with self.subTest(paths=paths):
                self.assertEqual(classify(paths), expected)

    def test_scope_on_actual_checkout(self):
        for event in ("pull_request", "push", "merge_group"):
            self.assertEqual(determine_scope(event, self.BASE, self.HEAD,
                             self.simulated_git(b"website/deleted\0")), (False, True))
        self.assertEqual(determine_scope("pull_request", self.BASE, self.HEAD,
                         self.simulated_git(b"website/old\0adapter/new\0")), BOTH)

    def test_conservative_fallback(self):
        for event, base in (("workflow_dispatch", self.BASE), ("push", "0" * 40),
                            ("pull_request", ""), ("merge_group", "not-a-sha")):
            self.assertEqual(determine_scope(event, base, self.HEAD,
                             self.simulated_git(b"website/changed\0")), BOTH)
        self.assertEqual(determine_scope("push", self.BASE, self.HEAD,
                         self.simulated_git(b"website/changed\0", error=True)), BOTH)
        for data in (b"", b"website/nonterminated"):
            self.assertEqual(determine_scope("push", self.BASE, self.HEAD,
                             self.simulated_git(data)), BOTH)

    def test_wrong_checkout_fails(self):
        with self.assertRaises(ValueError):
            determine_scope("pull_request", self.BASE, self.HEAD,
                            self.simulated_git(b"website/changed\0", wrong_checkout=True))


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        unittest.main(argv=[sys.argv[0]])
    elif len(sys.argv) == 1:
        core, website = determine_scope(
            os.environ["GITHUB_EVENT_NAME"], os.environ.get("BASE_SHA", ""),
            os.environ["GITHUB_SHA"],
        )
        print(f"core={str(core).lower()}")
        print(f"website={str(website).lower()}")
    else:
        raise SystemExit("Usage: ci_scope.py [--self-test]")
