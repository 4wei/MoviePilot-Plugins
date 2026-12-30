import os
import re

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))

FORBIDDEN_PATTERNS = [
    (r"192\.168\.\d+\.\d+", "private LAN IP"),
    (r"/vol02/1000-0-925dc5d9", "personal NAS volume path"),
    (r"/vol1/1000/docker", "personal NAS docker path"),
    (r"secrets\.env", "local secrets filename"),
]

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".pytest_cache", "dist"}
SCAN_EXTS = {".py", ".js", ".ts", ".vue", ".json", ".md", ".yml", ".yaml"}


def test_no_personal_data_or_secrets_in_source():
    violations = []
    this_file = os.path.abspath(__file__)
    for root, dirs, files in os.walk(REPO_ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fname in files:
            fpath = os.path.join(root, fname)
            if os.path.abspath(fpath) == this_file:
                continue
            _, ext = os.path.splitext(fname)
            if ext.lower() not in SCAN_EXTS:
                continue
            with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            for pattern, label in FORBIDDEN_PATTERNS:
                if re.search(pattern, content):
                    rel = os.path.relpath(fpath, REPO_ROOT)
                    violations.append(f"{rel}: matched {label} ({pattern})")
    assert not violations, "Sanitization check failed:\n" + "\n".join(violations)
