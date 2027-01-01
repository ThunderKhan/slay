# Windows product removal acceptance

**Test-only gate.** This harness cannot enable any mutation route. Run only native Windows on a GitHub-hosted local fixed-NTFS runner. The script checks runner identity, drive type, filesystem, and each ancestor of `RUNNER_TEMP` before allocating a new disposable fixture. All targets, swap destinations, junction referents, hardlinks, and outside sentinels are inside that fixture. No user paths are accepted.

| Gate | Ordinary file/dir removal | Hardlink, symlink, junction (name only) |
|---|---|---|
| `readonly` | refuse | refuse |
| `guarded-basic` | must succeed | refuse before stage |
| `guarded-links` | must succeed | must succeed; target survives |

`readonly` is the #21 baseline. Neither `readonly` nor `guarded-basic` is a full Windows deletion-parity pass. Read-only and locked children must fail before quarantine in these policies; a future independently reviewed read-only-attribute policy needs its own explicit gate.

## Native execution

Build the exact source revision and run from its checkout on the hosted Windows runner, after existing native read and console checks:

```powershell
python tests/integration/windows_removal_acceptance.py .\slay.exe --profile readonly
# Later candidate explicitly claiming ordinary guarded Windows deletion:
python tests/integration/windows_removal_acceptance.py .\slay.exe --profile guarded-basic
# Only after native name-only hardlink and reparse support is enabled:
python tests/integration/windows_removal_acceptance.py .\slay.exe --profile guarded-links
```

Linux `--list` and syntax checks validate harness structure, not native behavior. The direct API test exercises the native bridge; the installed JavaScript adapter and real native console tests remain separate mandatory gates.

## Assertions

- Exact scan paths and 24-byte native volume/file IDs via `GetFileInformationByHandleEx(FileIdInfo)` on no-follow handles; native/slash path spelling, JSON and NDJSON, Unicode/spaces, root containment.
- Dry-run, missing `-y`, and explicit 'n' at the actual confirmation prompt leave markers intact and create no stage. Successful confirmed mutation requires actual absence, not just a success line.
- Synchronize on the actual batch prompt after scan; attempt target, ancestor, and root swaps. If a retained handle blocks replacement, verify the original and cancel. If the swap succeeds, confirm and require refusal with both IDs and marker bytes preserved. This is not a timing-based race test.
- Direct normal-file and directory mutation, absent-path idempotence when guarded support is enabled.
- Direct and nested hardlinks, file/dir symlinks, dangling symlinks and junctions. The guarded-links profile requires name-only removal, exact referent ID/bytes and hardlink count minus one. Other policies require refusal and the retained name. Unavailable symlink creation privilege is explicitly unverified; guarded-links fails rather than skipping required coverage.
- Refuse junction roots and direct reparse ancestors; scoped siblings are untouched.
- A held non-share-delete Windows handle and a readonly marker independently force preflight refusal; marker bytes/IDs and attributes retained, no staging. Cleanup restores only the synthetic readonly marker's attribute.
- Success requires no stage and expected parent directory entries. Machine/redirected output must not contain ANSI or misreport failure.

## Interruption/recovery is an additional product acceptance gate

The public binary exposes no test-only mutation controls. Do not race a subprocess kill or add a production debug switch to force interruption. Optional `--recovery-probe` is a separate fixture-only binary built from the candidate's actual guard source with deterministic stop boundaries. It does not exist at the #21 read-only baseline. A run without it explicitly reports product post-quarantine interruption unverified.

The driver must reject non-hosted Windows, nonlocal/non-NTFS paths and paths outside the harness-created `slay-win-removal-acceptance-*` fixture beneath `RUNNER_TEMP`. It accepts no CLI path arguments. Environment fields `SLAY_TEST_FIXTURE`, `SLAY_TEST_ROOT`, `SLAY_TEST_TARGET`, and `SLAY_TEST_CANCEL_AFTER` designate the fixture and stop boundary. Invoke the actual guard, stop after quarantine and before zero or after exactly one leaf disposition, never automatically retry, emit only JSON on stdout:

```json
{
  "success": false,
  "cancelled": true,
  "removedLeaves": 0,
  "recoveryPath": "<fresh sibling .slay-* directory>",
  "stagedTarget": "<recoveryPath>/item"
}
```

`pending` is accepted in place of `item`. Return zero only when the requested controlled stop occurred. The harness verifies the reported recovery path before opening it, the staged root's original ID and original-name absence, exact survivor count and marker IDs/bytes, and outside sentinel. It does not remove or retry a staged item through Slay. Fixture teardown is isolated to the disposable runner root. Independent research proof is not a product-linked cancellation driver.

This fixture suite does not certify arbitrary network/removable filesystems, namespace/device/ADS paths, nonprivate concurrent attackers, privilege bypasses or unsupported reparse classifications. No supported-policy label waives separate review of those rejection paths or installed-artifact tests.
