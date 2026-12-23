import argparse
import json
import re
import subprocess
import sys


def run_cmd(cmd: list[str]) -> str:
    """运行系统命令并返回去除首尾空白的标准输出。"""
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=5, check=True)
        return res.stdout.strip()
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError) as e:
        print(f"[ERROR] Command {' '.join(cmd)} failed: {e}", file=sys.stderr)
        sys.exit(1)


def collect_metrics() -> dict:
    uptime_out = run_cmd(["uptime", "-p"])
    free_out = run_cmd(["free", "-m"])
    df_out = run_cmd(["df", "-Ph", "/"])
    ss_out = run_cmd(["ss", "-lnt"])

    mem_match = re.search(r"Mem:(?:\s+\d+){5}\s+(\d+)", free_out)
    df_match = re.search(r"(\d+)%", df_out)
    listening = re.findall(r"LISTEN\s+\d+\s+\d+\s+(\S+)", ss_out)

    return {
        "uptime": uptime_out,
        "avail_mb": int(mem_match.group(1)) if mem_match else None,
        "disk_pct": int(df_match.group(1)) if df_match else None,
        "listening": listening,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="System health & port probe")
    parser.add_argument("--json", action="store_true", help="Output result as JSON")
    args = parser.parse_args()

    report = collect_metrics()

    if args.json:
        print(json.dumps(report, indent=2))
        return

    print(f"{' System Probe Report ':=^40}")
    print(f"{'uptime:':<14}{report['uptime']}")
    print(f"{'avail_mb:':<14}{report['avail_mb']} MB")
    print(f"{'disk_pct:':<14}{report['disk_pct']}%")
    print("listening:")
    if report["listening"]:
        print("  " + "\n  ".join(report["listening"]))
    else:
        print("  (none)")


if __name__ == "__main__":
    main()
