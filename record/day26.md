# Day 26 (2026-12-26) - `.env` 密钥隔离、Webhook 告警、`pytest` Mock 与 `ruff`

> 今日目标：完善 [http_probe.py](../scripts/http_probe.py) 的告警推送与密钥隔离（`python-dotenv`），使用 `pytest` + `unittest.mock` 为核心函数编写 5 个离线单元测试（[test_http_probe.py](../tests/test_http_probe.py)），并通过 `ruff` 静态检查收尾 W07。

---

## 一、`.env` 密钥隔离与 `python-dotenv`

### 1. 配置与代码分离原则
* **`.env`（本地私有，加入 `.gitignore` 绝不入库）**：存放真实 Webhook URL / API Token。
* **`.env.example`（提交进 GitHub）**：只保留键名和占位示例，告诉协作者或部署机器需要配置哪些变量。
* **代码读取**：
  ```python
  import os
  from dotenv import load_dotenv

  load_dotenv()  # 读取当前目录 .env 文件加载进环境变量
  webhook_url = os.getenv("WEBHOOK_URL")  # 未配置时安全返回 None
  ```

### 2. VS Code `.env` 自动注入开关排查
* VS Code 检测到 `.env` 时会询问是否启用 `python.terminal.useEnvFile`；建议关闭，防止编辑器提前把 `.env` 塞进集成终端环境变量，干扰验证 `load_dotenv()` 是否真正生效。
* 若已开启，取消勾选工作区设置并执行 `unset WEBHOOK_URL` 清理当前会话即可。

---

## 二、Webhook 告警推送（`requests.post`）

在 [http_probe.py](../scripts/http_probe.py) 中新增 `send_alert()`：
```python
def send_alert(webhook_url: str, message: str, timeout: float = 5.0) -> bool:
    try:
        resp = requests.post(webhook_url, json={"text": message}, timeout=timeout)
        return 200 <= resp.status_code < 400
    except requests.RequestException:
        return False
```
* `json={"text": message}` 自动将 Python 字典序列化为 JSON 请求体并设置请求头。
* 实测 `https://httpbin.org/status/500` 连续失败 3 次后，成功向 `.env` 中配置的 `https://httpbin.org/post` 推送告警（`[INFO] post success`）。

---

## 三、单元测试（`pytest` + `unittest.mock`）

### 1. 为什么使用 Mock
单元测试只验证自身代码逻辑，不应依赖外网可用性与耗时。通过 `@patch(...)` 与 `MagicMock` 将 `requests.get` / `requests.post` 替换为假替身，可在 `0.13s` 内离线跑完全部 5 条用例：
* `return_value`：设定假函数调用后返回的假响应对象；
* `side_effect`：设定假函数调用时抛出的异常（如 `requests.Timeout`）。

### 2. 自定义测试用例记录

```python
@patch("scripts.http_probe.requests.get")  # 必须传字符串路径；暂时替换 scripts/http_probe.py 中的 requests.get
def test_probe_once_ok(mock_get):          # pytest 只识别 test_ 开头的函数
    fake_resp = MagicMock()                # 模拟返回数据
    fake_resp.status_code = 200
    fake_resp.elapsed.total_seconds.return_value = 0.123  # 0.123 秒 -> probe_once 会乘 1000 转成 123.0ms
    mock_get.return_value = fake_resp      # 将模拟的返回数据真正作为假函数的返回值

    ok, detail = probe_once("http://example.com", 5.0)
    assert ok is True
    assert "123.0ms" in detail
```

---

## 四、`ruff` 代码检查与今日踩坑复盘

1. **`pytest` 误扫 `scripts/regex_test.py` 报错 `required: log_file`**：
   * `pytest` 默认自动发现 `test_*.py` 和 **`*_test.py`** 文件；Day 22 的 `regex_test.py` 以 `_test.py` 结尾且 `parser.parse_args()` 写在全局作用域，导致 `python -m pytest` 全盘扫描时直接触发 `argparse` 报错。
   * 解决：显式指定测试目录 `python -m pytest -v tests/`（并坚持把 `argparse` 放进 `main()` + `if __name__ == "__main__":`）。
2. **`MagicMock` 属性名误写为 `post_value`**：
   * `MagicMock` 只识别固定属性 **`return_value`**；误写成 `mock_get.post_value = fake_resp` 时，被测函数拿到的 `resp` 仍是默认空 `MagicMock`，导致比较 `200 <= resp.status_code < 400` 报 `TypeError: '<=' not supported between instances of 'int' and 'MagicMock'`。
3. **`ruff check` `I001` 导入排序提示**：
   * Python 规范要求顶部 `import` 按“标准库 → 空行 → 第三方库 → 空行 → 本地模块”分组排序；使用 `ruff check --fix` 一键自动整理后全部通过（`All checks passed!`）。
