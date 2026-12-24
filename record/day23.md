# Day 23 (2026-12-23) - `subprocess.run` 实战：Python 系统巡检工具

> 今日目标：在分支 `feat/py-sys-probe` 上掌握 `subprocess.run` 与 Python 函数封装（`def`），将前面学过的 `uptime`、`free`、`df`、`ss` 与正则、`argparse`、`json` 串联成结构化巡检工具 [sys_probe.py](../scripts/sys_probe.py)。

---

## 一、核心知识点

### 1. `subprocess.run` 安全调用系统命令
```python
res = subprocess.run(cmd, capture_output=True, text=True, timeout=5, check=True)
```
* **命令传列表**（如 `["df", "-Ph", "/"]`）而不使用 `shell=True`：避免参数拼接引发命令注入风险；因不走 Shell，列表中不能直接写 `|` 或 `>`，拿到 `res.stdout` 后直接用 Python 正则处理更安全。
* **四大常用参数**：
  * `capture_output=True`：捕获 `stdout` 和 `stderr`；
  * `text=True`：解码为字符串 `str`（默认是 `bytes`）；
  * `timeout=5`：超时保护，防止外部命令卡死；
  * `check=True`：退出码非 `0` 时自动抛出 `CalledProcessError`。

### 2. Python 函数封装（`def`）与异常查询
* 使用 `def run_cmd(cmd: list[str]) -> str:` 封装重复调用逻辑；Python 的 `return` 可直接返回任意类型数据给调用方。
* **不死记异常名**：可通过 VS Code `Ctrl + 左键` 跳转源码后搜 `raise `、`python3 -m pydoc subprocess.run`，或先运行触发异常看 traceback 最后一行。
* `FileNotFoundError` 属于 Python 全局内置异常（无需加 `subprocess.`）；`CalledProcessError` 与 `TimeoutExpired` 均继承自 `subprocess.SubprocessError`。

### 3. 字符串与列表格式化
* `res.stdout.strip()`：去除命令输出末尾多余换行。
* `"\n  ".join(ports)`：用指定分隔符把字符串列表优雅地拼成多行缩进文本。
* **高效局部调试技巧**：调试单行正则优先用终端 `python3` 交互式 REPL 或 `python3 -c '...'`，无需新建临时测试文件；VS Code 中选中多行按 `Ctrl + /` 可一键批量注释/取消注释。

---

## 二、实战细节与正则复盘

1. **提取 `free -m` 可用内存**：`r'Mem:(?:\s+\d+){5}\s+(\d+)'`
   * 用非捕获分组 `(?:\s+\d+){5}` 跳过前 5 列数字，精准捕获第 6 列 `available`。
2. **提取 `ss -lnt` 监听地址与端口**：`r'LISTEN\s+\d+\s+\d+\s+(\S+)'`
   * **真实环境发现**：Ubuntu 下会出现 `127.0.0.53%lo:53`（`systemd-resolved` DNS 服务绑定在 `lo` 回环网卡接口上的写法），因此地址列不能写死 `[\d.]+`，用 `\S+` 才能兼容 IPv4、IPv6 `[::]` 与 `%网卡` 后缀。
   * **防高并发漏抓**：`LISTEN` 后面的 `Recv-Q` 平时为 `0`，但高并发排队时可能非零，不能写死 `LISTEN 0`，需写成 `LISTEN\s+\d+\s+\d+`。

---

## 三、今日勘误与踩坑复盘

1. **`try / except` 中误用 `return res.stderr`**：
   * 若 `subprocess.run(...)` 抛异常中断，`res` 根本未赋值成功，在 `except` 里访问 `res.stderr` 会触发 `UnboundLocalError`；巡检脚本遇到命令失败应直接打印报错到 `sys.stderr` 后 `sys.exit(1)`（或返回 `""`）。
2. **`--json` 输出逻辑遗漏**：
   * 初版先 `for` 打印了文本结果，最后 `if args.json: res_json = json.dumps(...)` 既未打印也没跳过文本分支；应将 JSON 分支放在打印前并用 `if args.json: ... return` 互斥输出。
3. **VS Code 右上角运行按钮陷阱**：
   * 直接点击 ▶️ 会用系统 `/usr/bin/python3` 从软件安装目录启动，不走 `.venv` 且无法灵活传 `--json` 参数，日常 CLI 工具应坚持在终端手动运行。

---

## 四、优化前初版代码与改进对照

### 1. 优化前初版代码（`/tmp/probe_lab/sys_probe.py`）
```python
import subprocess
import sys
import re
import json
import argparse

parser=argparse.ArgumentParser()
parser.add_argument("--json",action="store_true")
args=parser.parse_args()

def run_cmd(cmd:list[str]) -> str :
    try:
        res=subprocess.run(cmd,capture_output=True,text=True,timeout=5,check=True)
        return res.stdout
    
    except(subprocess.CalledProcessError,subprocess.TimeoutExpired,FileNotFoundError) as e:
        print(f"[ERROR] Command failed:{e}",file=sys.stderr)
        sys.exit(1)

result=dict()
cmds=(["uptime","-p"],["free","-m"],["df","-Ph","/"],["ss","-lnt"])
for cmd in cmds:
    res=run_cmd(cmd)
    if res:
        match cmd:
            case ["free","-m"]:
                ans=re.search(r'Mem:(?:\s+\d+){5}\s+(\d+)',res)
                if ans:
                    result[str(cmd)]=ans.group(1)
            case ["ss","-lnt"]:
                ans=re.findall(r'LISTEN\s+\d+\s+\d+\s+(\S+)',res)
                if ans:
                    result[str(cmd)]=ans
            case ["df","-Ph","/"]:
                ans=re.search(r'(\d+)%',res)
                if ans:
                    result[str(cmd)]=ans.group(1)
            case _:
                result[str(cmd)]=res
for i in result:
    print(f"{i}:\n{result[i]}")

if args.json:
    res_json=json.dumps(result,indent=2)
```

### 2. 主要优化点说明
1. **函数拆分与入口保护**：将采集逻辑抽成 `collect_metrics()`，主流程放进 `main()` 并加 `if __name__ == "__main__":`，后续方便做 `pytest` 单元测试或被其他模块导入。
2. **输出互斥修复**：初版先 `for` 打印了文本结果，最后 `if args.json:` 只赋给了 `res_json` 变量而未 `print`；优化后改为 `if args.json: print(...) return` 互斥分支。
3. **语义化字段与数据类型**：用 `"uptime"` / `"avail_mb"` / `"disk_pct"` / `"listening"` 替代 `str(cmd)`（如 `"['free', '-m']"`），并将数字结果转为 `int`、在 `run_cmd` 中顺手 `.strip()` 去掉末尾换行。
4. **终端报告排版**：用 `f"{...:=^40}"`、`f"{...:<14}"` 及 `"\n  ".join(...)` 将输出对齐。

