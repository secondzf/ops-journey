import argparse
import re
import subprocess
import sys
from pathlib import Path

import yaml


def load_config(config_path: Path) -> dict:
    if not config_path.is_file():
        raise FileNotFoundError(f"Missing config: {config_path}")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def check_service(cmd: list[str]) -> tuple[bool, int]:
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=5, check=True)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
        return False, 0

    m = re.search(r"latency=(\d+)ms.*status=(\d+)", res.stdout)
    if not m:
        return False, 0
    return m.group(2) == "200", int(m.group(1))


def main() -> None:
    parser = argparse.ArgumentParser(description="Service audit tool")
    parser.add_argument("config", help="Path to YAML config")
    args = parser.parse_args()

    cfg = load_config(Path(args.config))
    ok, latency = check_service(cfg["check_cmd"])
    if ok:
        print(f"[OK] {cfg['service']} ({latency}ms)")
        sys.exit(0)
    print(f"[FAIL] {cfg['service']}", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
