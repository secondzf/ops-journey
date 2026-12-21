# Day 21 (2026-12-21) - Python CLI 日志分析工具：`argparse`、`Counter` 与流式读取

> 今日目标：在分支 `feat/py-log-analyzer` 上实现标准 Python 运维 CLI 工具 [log_analyzer.py](../scripts/log_analyzer.py)，支持大文件流式读取、正则提取、`-n/--top` 参数、`--json` 机器输出与对齐排版报告。

---

## 一、核心工程模块与概念

### 1. 大文件流式读取（`for line in f:`）
* 生产环境日志动辄数 GB，不能用 `f.read()` / `f.readlines()` 一次全读进内存（容易 OOM）。
* 用 `for line in f:` 按行迭代，每次只在内存中保留一行；配合 `errors="replace"`，遇到个别坏字节时用替换符兜底，防止 `UnicodeDecodeError` 中断整份日志分析。

### 2. `argparse` 与面向对象基础
* **类 vs 对象（实例）**：`ArgumentParser` 是类（图纸），`parser = argparse.ArgumentParser(...)` 是按图纸创建出来的具体对象（把数据和操作数据的 `.方法()` 封装在一起）。
* **`args = parser.parse_args()` 的数据流**：
  1. 读取命令行原始字符串列表 `sys.argv[1:]`；
  2. 按 `add_argument(...)` 规则校验必填项并转换类型（如 `type=int` 把 `"2"` 转为 `2`，`action="store_true"` 把 `--json` 转为 `True/False`）；
  3. 打包返回 `argparse.Namespace` 对象，之后通过 `args.log_file`、`args.top`、`args.json` 直接取值。

### 3. `collections.Counter` 与 `json.dumps`
* **`Counter()`**：专门用于计数的字典子类，支持直接 `counter[key] += 1`，并用 `counter.most_common(n)` 直接返回降序 Top N 列表。
* **`json.dumps(res, indent=2)`**：与 `json.load(f)` 相反，把 Python 字典序列化成 JSON 字符串（`indent=2` 自动换行并缩进 2 空格；Python 元组会自动转为 JSON 数组 `[]`）。

### 4. f-string 对齐排版模板
通用格式：`{变量:填充符对齐方式总宽度}`
* `=`：填充字符（不写默认空格）；
* `^` / `<` / `>`：居中 / 左对齐 / 右对齐；
* `40` / `16` / `4`：固定总字符宽度。

---

## 二、脚本实现与测试输出（`scripts/log_analyzer.py`）

```python
import re
import sys
import json
import argparse
from pathlib import Path
from collections import Counter

parser = argparse.ArgumentParser(description="Analyze Nginx access logs")  # 创建解析器对象
parser.add_argument("log_file", help="Path to access log file")
parser.add_argument("-n", "--top", type=int, default=5, help="Top N IPs (default: 5)")
parser.add_argument("--json", action="store_true", help="Output result as JSON")
args = parser.parse_args()

path = Path(args.log_file)
if not path.is_file():
    print("File Not Exist", file=sys.stderr)
    sys.exit(1)

total_lines = 0
error_num = 0
ip_counter = Counter()
code_counter = Counter()

with open(path, "r", encoding="utf-8", errors="replace") as f:  # errors="replace" 将非法编码字节替换为占位符，防崩溃
    for line in f:  # 逐行流式读取
        total_lines += 1
        m = re.search(r'^(\S+) .*?" (\d{3}) ', line)
        # ^ 行首；(\S+) 第1组捕获非空白字符(IP)；.*? 非贪婪跳过中间内容直到出现 '" '；(\d{3}) 第2组捕获3位状态码
        if not m:
            continue
        ip_counter[m.group(1)] += 1
        code_counter[m.group(2)] += 1
        if int(m.group(2)) >= 400:
            error_num += 1

res = {
    "total_lines": total_lines,
    "error_num": error_num,
    "Top_IPs": ip_counter.most_common(args.top),
    "code_num": code_counter.most_common(),
}

if args.json:
    print(json.dumps(res, indent=2))  # 将字典转为缩进2空格的 JSON 字符串输出
else:
    title = f"Log Report: {path.name}"
    print(f"{title:=^40}")  # = 填充、^ 居中、总宽 40
    for key in res:
        match key:
            case "total_lines" | "error_num":
                nkey = f"{key}:"
                print(f"{nkey:<16}{res[key]:>4}")
            case _:
                print(f"{key}:")
                for i, j in res[key]:
                    print(f"{i:<16}{j:>4}")
```

终端排版输出与 `--json` 验证：
```text
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ python scripts/log_analyzer.py /tmp/test_access.log
======Log Report: test_access.log=======
total_lines:      10
error_num:         6
Top_IPs:
192.168.1.10       3
10.0.0.5           3
203.0.113.8        3
code_num:
200                3
404                3
403                1
500                1
502                1
```

---

## 三、今日勘误与踩坑复盘

1. **漏写 `import json`**：代码中使用了 `json.dumps`，初期未导入 `json` 模块（测试 `--json` 开关前容易遗漏）。
2. **`m.group` 漏加括号 `(2)`**：写成 `int(m.group)` 拿到的是方法对象而非匹配字符串，一度改用字符串比较 `m.group(2) >= "400"`；数字状态码应坚持 `int(m.group(2)) >= 400` 数值比较，避免字典序陷阱（如 `"99" >= "400"`）。
3. **`match / case` 细节**：`case` 中把 `"total_lines"` 误写为空格 `"total lines"` 导致无法命中；默认分支写法为 `case _:`。
4. **笔记手敲复现三处笔误（已修正）**：
   * `from pathlin import Path` → 应为 `pathlib`；
   * `add_argument("logfile")` 与后面 `args.log_file` 名称不一致；
   * 正则 ` *?` 漏了 `.`（只匹配空格而不匹配任意字符），应为 `.*?`。
5. **计划调整**：在 [WEEKLY_PLAN.md](../WEEKLY_PLAN.md) 的 W05 中补充安排了 1 天的“正则专项实战”（Day 22），集中打通高频元字符与分组提取。
