import sys
import re
import json
import yaml
from pathlib import Path

if len(sys.argv) <2:
    print("Usage <PATH> Lack",file=sys.stderr)
    sys.exit(1)

path = Path(sys.argv[1])
if not path.is_file() :
    print("ERROR PATH",file=sys.stderr)
    sys.exit(1)

if path.suffix.lower() not in {".json",".yaml",".yml"}:
    print("File Type Error",file=sys.stderr)
    sys.exit(1)

try:
    with open(path,'r',encoding="utf-8") as f:
        if path.suffix.lower() == ".json":
            data=json.load(f)
        else :
            data=yaml.safe_load(f)
except (json.JSONDecodeError,yaml.YAMLError) as e:
    print(f"[ERROR] Invalid config syntax:{e}",file=sys.stderr)
    sys.exit(1)

if not isinstance(data,dict):
    print("File Error, Please Check",file=sys.stderr)
    sys.exit(1)

flag0,flag1,flag2=1,1,1

for i in ("service_name","port","env"):
    if i not in data.keys():
        print(f"Without key:{i}",file=sys.stderr)
        sys.exit(1)
    match i:
        case "service_name" :
            if not isinstance(data[i],str) or not re.fullmatch(r"[a-z][a-z0-9-]{1,30}",data[i]):
                flag0=0
        case "port" :
            if isinstance(data[i],int) and (not isinstance(data[i],bool)) and (1<=data[i]<=65535):
                pass
            else:
                flag1=0
        case "env" :
            if data[i] not in {"dev","staging","prod"}:
                flag2=0

for i,j in (("service",flag0),("port",flag1),("env",flag2)):
    if j==0:
        print(f"[ERROR]:{i}\n",file=sys.stderr)
if flag0==flag1==flag2==1:
    print("[OK]")
    sys.exit(0)
else:
    sys.exit(1)


        
