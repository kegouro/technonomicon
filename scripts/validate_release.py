from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*command: str) -> None:
    print("+", " ".join(command))
    subprocess.run(command, cwd=ROOT, check=True)


def main() -> int:
    run(sys.executable, "-m", "compileall", "-q", "src")
    run(sys.executable, "scripts/regenerate_legacy_shims.py")
    run(sys.executable, "scripts/validate_brand.py")
    run(sys.executable, "scripts/export_schemas.py")
    run(sys.executable, "-m", "pytest")
    run(sys.executable, "scripts/run_seed_benchmark.py")
    report = json.loads((ROOT / "reports/seed_benchmark.json").read_text(encoding="utf-8"))
    assert report["claims_allowed"] is False
    print("Release validation completed without promoting seed benchmark claims.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
