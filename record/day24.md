# Day 24 (2026-12-24) - Python HTTP 健康探活：`requests` 与 `logging` 轮转日志

> 今日目标：在分支 `feat/py_http_probe` 上实现带轮转日志、超时保护与连续失败告警的 HTTP 探活工具 [http_probe.py](../scripts/http_probe.py)，为后续 `python-dotenv` 告警推送与 `pytest` 单元测试打好基础。

---

## 一、核心知识点

### 1. `requests` 发 HTTP 探活请求
* **`requests.get(url, timeout=timeout)`**：`timeout` 必须用**关键字传参**（第 2 个位置参数是 URL 查询字典 `params`），且生产/运维脚本必须设置超时，防止对端卡死导致进程无限阻塞。
* **返回对象 `resp`**：`resp.status_code`（状态码 `int`）、`resp.elapsed.total_seconds() * 1000`（毫秒耗时）。
* **异常与状态码分工**：网络超时/断网/DNS 失败会抛出 `requests.RequestException`；服务器返回 `404`/`500` **不会抛异常**，需显式校验 `200 <= status < 400`。
* **`assert` vs `if` 校验**：`assert` 在 `python -O` 优化模式下会被跳过，业务校验应使用 `if/else` 返回状态并保留完整耗时或错误详情，把 `assert` 留给 `pytest` 测试使用。

### 2. `logging` 流水线与 `RotatingFileHandler`
* **三零件架构**：`Logger`（`getLogger` + `setLevel` 总门槛）→ `Formatter`（时间/级别/正文排版模板）→ `Handler`（`StreamHandler` 终端 + `RotatingFileHandler` 文件）。
* **轮转防爆盘**：`RotatingFileHandler(log_file, maxBytes=1024*1024, backupCount=3)` 单文件满 1MB 自动归档为 `.log.1`~`.log.3`，避免长期运行撑爆磁盘。
* **`if not logger.handlers:`**：防止函数被多次调用时重复挂载 Handler 导致一条日志打印多遍。

---

## 二、优化后代码（含行注释说明优化点）

```python
import argparse
import logging
import sys
import time
from logging.handlers import RotatingFileHandler

import requests


def setup_logger(log_file: str) -> logging.Logger:
    logger = logging.getLogger("http_probe")
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

    sh = logging.StreamHandler()
    sh.setFormatter(fmt)

    fh = RotatingFileHandler(
        log_file, maxBytes=1024 * 1024, backupCount=3, encoding="utf-8"
    )
    fh.setFormatter(fmt)

    if not logger.handlers:
        logger.addHandler(sh)
        logger.addHandler(fh)
    return logger


def probe_once(url: str, timeout: float) -> tuple[bool, str]:
    try:
        resp = requests.get(url, timeout=timeout)
        latency_ms = resp.elapsed.total_seconds() * 1000
        status = resp.status_code
        if 200 <= status < 400:
            return True, f"OK! time cost:{latency_ms:.1f}ms"
        return False, f"Status Code Error:{status}"  # 优化1：修正拼写 Statue -> Status，且去掉冗余 else 提前返回
    except requests.RequestException as e:
        return False, str(e)


def main() -> None:
    # 优化2：将 argparse 移入 main() 内部，避免后续 pytest 导入 probe_once 时在模块顶层抢先解析 pytest 命令行参数而报错
    parser = argparse.ArgumentParser(description="Network Probe")
    parser.add_argument("url", help="Necessary URL to Probe")
    parser.add_argument("-n", "--attempts", type=int, default=5)
    parser.add_argument("-t", "--timeout", type=float, default=5.0)
    parser.add_argument("--log_file", default="/tmp/http_probe.log", help="Path of Logs")
    args = parser.parse_args()

    logger = setup_logger(args.log_file)
    fail_times = 0
    for i in range(1, args.attempts + 1):
        res, message = probe_once(args.url, args.timeout)  # 优化3：直接用元组拆包替代 ans[0] / ans[1] 下标访问
        if res:
            fail_times = 0
            logger.info(f"round:{i};result:{res};detail:{message}")
        else:
            fail_times += 1
            logger.warning(f"round:{i};result:{res};detail:{message}")

        # 优化4：先检查告警并退出，避免触发告警后仍多睡 1 秒
        if fail_times >= 3 or fail_times == args.attempts:
            logger.error(f"[ALERT] Fail times achieve:{fail_times}")
            sys.exit(1)

        # 优化5：仅在还有下一轮时才 sleep，最后一轮结束不白等 1 秒
        if i < args.attempts:
            time.sleep(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
```

---

## 三、优化前初版代码对照

```python
import argparse
import logging
import requests
import sys
import time
from logging.handlers import RotatingFileHandler

parser=argparse.ArgumentParser(description="Network Probe")
parser.add_argument("url",help="Necessary URL to Probe")
parser.add_argument("-n","--attempts",type=int,default=5)
parser.add_argument("-t","--timeout",type=float,default=5.0)
parser.add_argument("--log_file",default="/tmp/http_probe.log",help="Path of Logs")
args=parser.parse_args()

def setup_logger(log_file:str) -> logging.Logger:
    logger=logging.getLogger("http_probe")
    logger.setLevel(logging.INFO)
    fmt=logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

    sh =logging.StreamHandler()
    sh.setFormatter(fmt)

    fh=RotatingFileHandler(log_file,maxBytes=1024*1024,backupCount=3,encoding="utf-8")
    fh.setFormatter(fmt)

    if not logger.handlers:
        logger.addHandler(sh)
        logger.addHandler(fh)
    return logger

def probe_once(url:str,timeout:float) -> tuple[bool,str]:
    try:
        resp=requests.get(url,timeout=timeout)
        latency_ms=resp.elapsed.total_seconds() * 1000
        status=resp.status_code
        if 200<=status<400:
            return(True,f"OK! time cost:{latency_ms:.1f}ms")
        else:
            return(False,f"Statue Code Error:{status}")
    except requests.RequestException as e:
        return (False,str(e))

def main():
    logger=setup_logger(args.log_file)
    fail_times=0
    for i in range(1,args.attempts+1):
        ans=probe_once(args.url,args.timeout)
        res=ans[0]
        message=ans[1]
        if res:
            fail_times=0
            logger.info(f"round:{i};result:{res};detail:{message}")
        else:
            fail_times += 1
            logger.warning(f"round:{i};result:{res};detail:{message}")

        time.sleep(1)
        if fail_times >=3 or fail_times==args.attempts:
            logger.error(f"[ALERT] Fail times achieve:{fail_times}")
            sys.exit(1)
    sys.exit(0)
if __name__ == "__main__":
    main()
```

---

## 四、今日踩坑与环境发现

1. **位置参数误传**：`requests.get(url, timeout)` 漏了 `timeout=`，导致 Pylance 报错 `float` 无法分配给 `params`（`ParamsType`）。
2. **类型注释元组语法**：函数返回注解写成 `-> (bool, str)` 触发 Pylance `reportInvalidTypeForm`，必须使用方括号 `-> tuple[bool, str]`。
3. **遗漏分支返回值与导入**：`if 200 <= status < 400:` 最初未写非 2xx/3xx 返回分支（4xx/5xx 会返回 `None`）；使用 `time.sleep(1)` 时顶部漏了 `import time`。
4. **本地代理转发现象**：实测 `http://127.0.0.1:59999` 时报错指向 `port=7890`，因为 `requests` 默认读取了环境代理变量把本地回环地址也转给了 7890 端口（与 `curl --noproxy '*'` / `NO_PROXY` 原理一致）。
