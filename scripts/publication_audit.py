"""Scan reachable Git blobs and the tracked tree without printing secret contents."""

import json
import re
import subprocess
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", "-c", f"safe.directory={Path.cwd().as_posix()}", *args])


def run():
    forbidden = re.compile(
        r"(^|/)(\.env(?:\..*)?|secrets\.toml|\.venv)(/|$)|"
        r"\.(joblib|pkl|task|npz|pem|key|mp4|avi|webm|jpe?g)$|"
        r"^(data/(raw|processed|samples)|model/artifacts)/(?!(README\.md|\.gitkeep)$).+",
        re.I,
    )
    patterns = [
        rb"gh[pousr]_[A-Za-z0-9]{30,}",
        rb"github_pat_[A-Za-z0-9_]{40,}",
        rb"AKIA[A-Z0-9]{16}",
        rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    ]
    findings, blobs = [], 0
    for line in git("rev-list", "--objects", "--all").decode().splitlines():
        oid, _, name = line.partition(" ")
        if git("cat-file", "-t", oid).strip() != b"blob":
            continue
        blobs += 1
        if forbidden.search(name):
            findings.append({"kind": "excluded_payload_path", "path": name, "blob": oid})
        payload = git("cat-file", "blob", oid)
        if any(re.search(pattern, payload) for pattern in patterns):
            findings.append({"kind": "credential_pattern", "path": name, "blob": oid})
    for name in git("ls-files", "--cached", "--others", "--exclude-standard").decode().splitlines():
        if forbidden.search(name):
            findings.append({"kind": "tracked_payload_path", "path": name})
        path = Path(name)
        if path.is_file() and any(re.search(p, path.read_bytes()) for p in patterns):
            findings.append({"kind": "working_tree_credential_pattern", "path": name})
    report = {
        "status": "PASS" if not findings else "BLOCKED",
        "reachable_blobs_scanned": blobs,
        "findings": findings,
        "scope": (
            "all locally reachable Git blobs and nonignored working files; "
            "common credential signatures and forbidden payload paths"
        ),
        "limits": (
            "Pattern scanning cannot prove absence of every possible secret; "
            "aggregate figures and notebook outputs reviewed separately."
        ),
        "release_contents": "source, aggregate results, executed notebook, notices and evidence",
        "private_payloads": (
            "model weights, data, feature rows, private media and detector binaries excluded"
        ),
    }
    Path("reports/evidence/publication-audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    assert not findings


if __name__ == "__main__":
    run()
