import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

parser = argparse.ArgumentParser(description="Analyze Nginx access logs")
parser.add_argument("log_file", help="Path to access log file")
parser.add_argument("-n", "--top", type=int, default=5, help="Top N IPs (default: 5)")
parser.add_argument("--json", action="store_true", help="Output result as JSON")
args=parser.parse_args()

path=Path(args.log_file)
if not path.is_file():
    print("File Not Exist",file=sys.stderr)
    sys.exit(1)

total_lines=0
error_num=0
ip_counter=Counter()
code_counter=Counter()

with open(path,'r',encoding="utf-8",errors="replace") as f:
    for line in f:
        total_lines += 1
        m=re.search(r'^(\S+) .*?" (\d{3}) ',line)
        if not m:
            continue
        ip_counter[m.group(1)] += 1
        code_counter[m.group(2)] += 1
        if int(m.group(2)) >= 400:
            error_num += 1

res={
    "total_lines":total_lines,
    "error_num":error_num,
    "Top_IPs":ip_counter.most_common(args.top),
    "code_num":code_counter.most_common()
}
if args.json:
    print(json.dumps(res,indent=2))
else:
    title = f"Log Report: {path.name}"
    print(f"{title:=^40}")
    for key,value in res.items():
        match key:
            case "total_lines"|"error_num":
                nkey=f"{key}:"
                print(f"{nkey:<16}{value:>4}")
            case _:
                print(f"{key}:")
                for i,j in value:
                    print(f"{i:<16}{j:>4}")
