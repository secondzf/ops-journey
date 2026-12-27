# Day 27 (2026-12-27) - 阶段二收口复习：`svc_audit` 排障与 `pytest` Mock 强化

> 今日目标：完成第二阶段（Git + Python 运维工程化）收口——修复 `ops-journey` 全仓 `ruff` 检查、补充 [pytest.ini](../pytest.ini) 与 [requirements.txt](../requirements.txt)；并在 `/tmp/day27` 独立完成不看笔记的综合排障与 Mock 单元测试考核，最终收进 [svc_audit.py](../scripts/svc_audit.py) 与 [test_svc_audit.py](../tests/test_svc_audit.py)。

---

## 一、仓库工程化收口结果
* 修复 [check_config.py](../scripts/check_config.py)（`SIM118`）、[log_analyzer.py](../scripts/log_analyzer.py)（`PLC0206`）与 [regex_test.py](../scripts/regex_test.py)（拆分 `log_reader` + `main()`）。
* 新增 [pytest.ini](../pytest.ini)（指定 `testpaths = tests`）与 [requirements.txt](../requirements.txt)。
* 全仓验证：`ruff check scripts/ tests/` → **`All checks passed!`**；`python -m pytest -v` → **`8 passed in 0.14s`**。

---

## 二、综合排障实战（`scripts/svc_audit.py`）

4 个典型隐患，实操时定位出两个，下面全部定位并修复：

```python
import argparse
import re
import subprocess
import sys
from pathlib import Path

import yaml

# [Bug 2] 原先将 argparse 写在全局作用域，导致 pytest 导入时抢先解析命令行参数报错 -> 移入 main()


def load_config(config_path: Path) -> dict:
    # [Bug 3] 原先写成 config_path.is_file（漏加括号），拿到方法对象永远为真，不会触发检查
    if not config_path.is_file():
        raise FileNotFoundError(f"Missing config: {config_path}")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def check_service(cmd: list[str]) -> tuple[bool, int]:
    # [Bug 4] 涉及外部命令/文件需用 try/except 保护（具体异常类可查标准库源码或先触发一次）
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=5, check=True)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
        return False, 0

    m = re.search(r"latency=(\d+)ms.*status=(\d+)", res.stdout)
    if not m:
        return False, 0
    # [Bug 1] m.group(2) 为 str，原先与整数 200 比较永远返回 False -> 改为 "200" 或 int(m.group(2)) == 200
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
```

---

## 三、`pytest` + Mock 单元测试（`tests/test_svc_audit.py`）

```python
import subprocess  # 下面用到 subprocess.TimeoutExpired 异常才导入；否则无需导入
from unittest.mock import MagicMock, patch

from scripts.svc_audit import check_service


@patch("scripts.svc_audit.subprocess.run")  # 必须传字符串；替换被测文件(scripts.svc_audit)中调用的 subprocess.run
def test_check_service_pass(mock_run):
    resp_fake = MagicMock()  # 记得加 () 才是实例化对象
    resp_fake.stdout = "OK: latency=42ms status=200"
    mock_run.return_value = resp_fake

    ok, detail = check_service(["example"])
    assert ok is True
    assert detail == 42  # 数字相等比较用 ==，不用 is


@patch("scripts.svc_audit.subprocess.run")
def test_check_service_fail(mock_run):
    resp_fake = MagicMock()
    resp_fake.stdout = "FAIL:timeout"
    mock_run.return_value = resp_fake

    ok, detail = check_service(["example"])
    assert ok is False
    assert detail == 0


# side_effect 传入异常实例（TimeoutExpired 需指定 cmd 和 timeout），调用时直接抛出异常，无需配置 return_value
@patch(
    "scripts.svc_audit.subprocess.run",
    side_effect=subprocess.TimeoutExpired(cmd=["echo"], timeout=5),
)
def test_check_service_timeout(mock_run):
    ok, detail = check_service(["example"])
    assert ok is False
    assert detail == 0
```

---

## 四、今日复盘与核心铁律

1. **导入语句铁律**：`import` 后面只能写到**文件夹 / `.py` 文件**（如 `import subprocess`）；要取文件内部的**类或函数**必须用 `from 文件路径 import 名字`（如 `from unittest.mock import MagicMock, patch`）；平时测试无需 `import pytest`。
2. **`@patch` 字符串公式**：**`"被测文件.该文件里调用它的写法"`**，且必须加引号传字符串（不加引号会先把函数求值传入，报 `AttributeError: 'function' object has no attribute 'rsplit'`）。
3. **相对导入与工作区高亮**：VS Code 工作区开在 `ops-journey` 时，跨目录查看 `/tmp/day27` 会让 `from svc_audit` 灰掉；但平铺脚本运行不允许写 `from .svc_audit`（报 `ImportError: attempted relative import with no known parent package`）。
4. **`MagicMock` 三个高频细节**：
   * 漏写 `()` 变成 `resp_fake = MagicMock` 会直接修改 **`MagicMock` 类本身** 的 `.stdout`，导致后续默认实例全继承同一值而阴差阳错 `PASSED`；
   * 必须用 `mock_run.return_value = resp_fake` 设定返回值，写成 `mock_run = resp_fake` 只会覆盖形参名导致形参在编辑器里变灰；
   * VS Code 配色提示：红棕 = 类、蓝 = 实例、灰 = 未使用的参数。
5. **脚本交付前“3 眼自检清单”**：
   * 顶层干净吗？（`argparse` 与执行逻辑都在 `main()` + `if __name__ == "__main__":` 内）
   * 外部交互兜底了吗？（`open`、`requests`、`subprocess.run` 都有 `try/except` 或 `is_file()`）
   * 括号和类型对吗？（方法调用带 `()` 了吗？`m.group(...)` 是 `str` 还是 `int`？数字对比用 `==` 而非 `is`）
