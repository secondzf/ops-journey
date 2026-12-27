import argparse
import re
import sys
from pathlib import Path


def log_reader(log_path:Path) -> dict:
    res = {
        "warn_or_error:": [],
        "ip_and_port:": [],
        "file_path:": [],
        "url:": [],
    }
    with open(log_path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if re.search(r"^[^#].*?(WARN|ERROR)", line):
                res["warn_or_error:"].append(line)

            m1 = re.search(r"^[^#].*?ip=((?:\d+\.){3}\d+):(\d+)", line)
            if m1:
                res["ip_and_port:"].append(f"{m1.group(1)}:{m1.group(2)}")

            m2 = re.search(r'^[^#].*?path="(.*?)"', line)
            if m2:
                res["file_path:"].append(m2.group(1))

            m3 = re.search(r"^[^#].*?(https?://\S+)", line)
            if m3:
                res["url:"].append(m3.group(1))
    return res
    
def main():
    parser = argparse.ArgumentParser(description="regex test")
    parser.add_argument("log_file", help="file path")
    args = parser.parse_args()

    log_path = Path(args.log_file)
    if not log_path.is_file():
        print("File Not Exist", file=sys.stderr)
        sys.exit(1)
    res=log_reader(log_path)
    for k, items in res.items():
        print(k)
        print(items)

if __name__ == "__main__":
    main()