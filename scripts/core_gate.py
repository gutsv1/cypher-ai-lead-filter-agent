#!/usr/bin/env python3
"""Cypher core-structure passphrase gate.

Enforces that no commit touches the canonical core (``lib/`` — filter rules,
industry IDs, slug tables, CANONICAL, delivery-pipeline, relay rules, and the
mechanised helpers) without the owner's passphrase.

The passphrase itself is NEVER stored here and NEVER printed. Only a salted
SHA-256 of it is stored (``EXPECTED``). A session proves it holds the passphrase
by having the platform export ``JHS_CORE_PASSPHRASE_VALUE`` (it does this when the
tool call references ``{{secret:CORE_PASSPHRASE.value}}``); the hook inherits that
env var from the ``git commit`` process.

Modes:
  --pre-commit   exit 1 if any staged file is under lib/ and the passphrase does
                 not verify; exit 0 otherwise.
  --check        exit 0/1 depending only on whether the passphrase verifies.
  (no args)      same as --check.

Exit codes: 0 = allowed, 1 = blocked. Output goes to stderr.
"""
import hashlib
import os
import subprocess
import sys

SALT = b"cypher-core-gate::v1::"
# sha256(SALT + passphrase). Computed once at setup from the owner's secret.
EXPECTED = "<SHA256_OF_SALT_PLUS_YOUR_PASSPHRASE>"

CORE_DIR = "lib/"


def _passphrase() -> str:
    # Prefer the platform-exported value; allow an explicit local override.
    return (
        os.environ.get("JHS_CORE_PASSPHRASE_VALUE")
        or os.environ.get("CYPHER_CORE_PASSPHRASE")
        or ""
    )


def verify(passphrase: str) -> bool:
    if not passphrase:
        return False
    digest = hashlib.sha256(SALT + passphrase.encode("utf-8")).hexdigest()
    return digest == EXPECTED


def _staged_files() -> list:
    try:
        out = subprocess.check_output(
            ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
            stderr=subprocess.DEVNULL,
        )
    except (OSError, subprocess.CalledProcessError):
        return []
    return [ln for ln in out.decode("utf-8", "replace").splitlines() if ln]


def _touches_core(files: list) -> bool:
    return any(f == CORE_DIR.rstrip("/") or f.startswith(CORE_DIR) for f in files)


def _fail(msg: str) -> int:
    print(f"core_gate: {msg}", file=sys.stderr)
    return 1


def main(argv: list) -> int:
    if "--pre-commit" in argv:
        files = _staged_files()
        if not files or not _touches_core(files):
            return 0
        if verify(_passphrase()):
            print("core_gate: PASS — core change authorised.", file=sys.stderr)
            return 0
        return _fail(
            "BLOCKED — this commit touches lib/ (the canonical core) but no valid "
            "passphrase was provided. Reference {{secret:CORE_PASSPHRASE.value}} in "
            "the command that runs the commit, or ask Command Center to make the core "
            "change. Core writes require the owner's passphrase."
        )

    if verify(_passphrase()):
        print("core_gate: PASS", file=sys.stderr)
        return 0
    return _fail(
        "no valid passphrase in JHS_CORE_PASSPHRASE_VALUE / CYPHER_CORE_PASSPHRASE."
    )


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
