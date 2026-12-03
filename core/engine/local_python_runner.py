"""Opt-in local Python runner for reviewed, trusted projects only.

This is NOT a sandbox. Never run untrusted code or use this on a public server.
No automatic dependency installation or network restrictions are provided.
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

def run(project: Path, entry: str, timeout: int = 15):
    root = project.resolve(strict=True)
    script = (root / entry).resolve(strict=True)
    if not root.is_dir() or not script.is_relative_to(root) or script.suffix != ".py" or not script.is_file():
        raise ValueError("Entry must be a Python file inside the project")
    if not 1 <= timeout <= 60:
        raise ValueError("Timeout must be 1–60 seconds")
    with tempfile.TemporaryDirectory(prefix="nexora-run-") as tmp:
        env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR", "PATH") if k in os.environ}
        env.update({"HOME": tmp, "USERPROFILE": tmp, "TEMP": tmp, "TMP": tmp, "TMPDIR": tmp})
        return subprocess.run([sys.executable, "-E", "-s", str(script)], cwd=root, env=env, stdin=subprocess.DEVNULL, timeout=timeout, check=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--entry", default="main.py")
    parser.add_argument("--timeout", type=int, default=15)
    parser.add_argument("--reviewed-trusted-code", action="store_true")
    args = parser.parse_args()
    if not args.reviewed_trusted_code:
        parser.error("Review all code and explicitly confirm --reviewed-trusted-code")
    try:
        result = run(args.project, args.entry, args.timeout)
        return result.returncode
    except subprocess.TimeoutExpired:
        print("Execution timed out; spawned child processes may remain.", file=sys.stderr)
        return 124
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
