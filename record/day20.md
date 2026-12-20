# Day 20 (2026-12-20) - Python 工程化起步：配置解析校验工具与分支开发流

> 今日目标：在 `ops-journey` 仓库正式启用 Git 分支开发流（`feat/py-config-check`），用 `pathlib`、`json`、`PyYAML`、`re`、`sys` 写出第一个运维配置校验脚本 [check_config.py](../scripts/check_config.py)。

---

## 一、分支开发起步与独立环境搭建

```bash
cd ~/ops-journey
git switch -c feat/py-config-check

# 将本地环境与编辑器配置加入 .gitignore
echo ".venv/" >> .gitignore
echo ".vscode/" >> .gitignore

python3 -m venv .venv
source .venv/bin/activate
pip install PyYAML
```

* **VS Code 误报处理**：
  * 刚切换工作区时 VS Code 尚未绑定 `.venv`，终端执行 `pip install PyYAML` 会误弹窗提示“装到了全局环境”，可用 `python3 -c "import yaml; print(yaml.__file__)"` 验证确实装进了 `ops-journey/.venv/`。
  * 过几秒插件自动 `re-discovering projects` 后即可识别 `.venv`。

---

## 二、核心知识点速记（Bash → Python 映射）

### 1. 命令行参数与标准输出/退出码（`sys`）
| 作用 | Bash 写法 | Python 写法（`import sys`） |
| :--- | :--- | :--- |
| 脚本自身名称 | `$0` | `sys.argv[0]` |
| 第 1 个参数 | `$1` | `sys.argv[1]` |
| 参数个数检查 | `[[ $# -eq 0 ]]` | `len(sys.argv) < 2`（`sys.argv` 包含脚本名本身） |
| 输出到标准错误 | `echo "..." >&2` | `print("...", file=sys.stderr)` |
| 带退出码结束 | `exit 1` / `exit 0` | `sys.exit(1)` / `sys.exit(0)` |

### 2. 现代路径处理（`pathlib.Path`）
替代老式的 `os.path` 字符串拼接：
* `path = Path(sys.argv[1])`：将字符串包装成路径对象。
* `path.is_file()`：判断文件是否存在且为普通文件。
* `path.suffix.lower()`：获取扩展名并转小写（如 `".yaml"`、`".json"`）。

### 3. `PyYAML` 与 `try / except`
* **安装名 vs 导入名**：安装包叫 `PyYAML`，代码里直接 `import yaml`。
* **必须用 `yaml.safe_load(f)`**：原生 `yaml.load()` 存在反序列化执行任意系统命令的安全风险；`safe_load()` 只解析基础纯数据类型（空 YAML 文件会返回 `None`，因此解析后需校验 `isinstance(data, dict)`）。
* **`try ... except`**：相当于 C++ 的 `try ... catch`，用元组 `(json.JSONDecodeError, yaml.YAMLError) as e` 一次兜住两种格式解析异常。

### 4. `match ... case` 与 `isinstance`
* Python 3.10+ 支持 `match ... case`，匹配后**无需写 `break`**，默认分支用 `case _:`。
* `isinstance(x, int)` 用于判断类型；注意 Python 中 `bool` 是 `int` 的子类（`isinstance(True, int)` 为 `True`），校验端口号时需排除 `not isinstance(x, bool)` 并限制范围 `1 <= port <= 65535`。
* `zip(a, b)` 可将两个序列按位置一一配对遍历。

### 5. 正则匹配（`re`）
* **`r"..."`（原始字符串）**：写正则一律加 `r`，防止 Python 提前转义反斜杠（如 `\d`、`\n`）。
* **三个核心方法区分**：
  * `re.fullmatch(模式, 文本)`：**整串 100% 匹配**（格式校验首选，无需手写 `^...$`）。
  * `re.search(模式, 文本)`：从文本中**搜索第一处**匹配（如从日志里捞 IP）。
  * `re.findall(模式, 文本)`：捞出**所有**匹配项并返回列表。
* **示例拆解** `r"[a-z][a-z0-9-]{1,30}"`：首字符必须是小写字母 `a-z`，后接 `1` 到 `30` 个小写字母、数字或短横线 `-`（总长 `2–31` 位）。

---

## 三、脚本实现与测试验证（`scripts/check_config.py`）

```python
import re
import sys  # 允许从命令行读参数，参考 Bash 的 $0/$1/$#
import json
import yaml  # 包名是 PyYAML，导入名是 yaml
from pathlib import Path

if len(sys.argv) < 2:  # 若直接写 if not sys.argv[1] 没传参会触发 IndexError 越界
    print("Usage <Path> Error", file=sys.stderr)
    sys.exit(1)

path = Path(sys.argv[1])
if not path.is_file():
    print("Error Path", file=sys.stderr)
    sys.exit(1)

if path.suffix.lower() not in {".json", ".yaml", ".yml"}:
    print("File Type Error", file=sys.stderr)
    sys.exit(1)

try:
    with open(path, "r", encoding="utf-8") as f:
        if path.suffix.lower() == ".json":
            data = json.load(f)
        else:
            data = yaml.safe_load(f)  # 防止执行恶意 YAML 标签中的危险命令
except (json.JSONDecodeError, yaml.YAMLError) as e:
    print(f"[ERROR] Invalid config syntax:{e}", file=sys.stderr)
    sys.exit(1)

if not isinstance(data, dict):
    print("File Error, Please Check", file=sys.stderr)
    sys.exit(1)

flag0, flag1, flag2 = 1, 1, 1

for i in ("service_name", "port", "env"):
    if i not in data.keys(): #可以简化成 in data
        print(f"Without key:{i}", file=sys.stderr)
        sys.exit(1)
    match i:
        case "service_name":
            if not isinstance(data[i], str) or not re.fullmatch(r"[a-z][a-z0-9-]{1,30}", data[i]):
                flag0 = 0
        case "port":
            if isinstance(data[i], int) and (not isinstance(data[i], bool)) and (1 <= data[i] <= 65535): #python 的int 类型包含bool
                pass
            else:
                flag1 = 0
        case "env":
            if data[i] not in {"dev", "staging", "prod"}:
                flag2 = 0

for i, j in (("service", flag0), ("port", flag1), ("env", flag2)):
    if j == 0:
        print(f"[ERROR]:{i}", file=sys.stderr)

if flag0 == flag1 == flag2 == 1:
    print("[OK]")
    sys.exit(0)
else:
    sys.exit(1)
```

实测结果：
```text
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ python scripts/check_config.py /tmp/good_service.yaml
[OK]
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ python scripts/check_config.py /tmp/bad_service.json
[ERROR] Invalid config syntax:Expecting ':' delimiter: line 2 column 19 (char 20)
# 补全 JSON 语法后再次检查字段：
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ python scripts/check_config.py /tmp/bad_service.json
[ERROR]:service
[ERROR]:port
[ERROR]:env
```

---

## 四、今日勘误与踩坑复盘

1. **激活虚拟环境连续手滑**：
   * 直接执行 `.venv/bin/activate` 报 `Permission denied`：该脚本刻意不给 `+x` 权限，强制用户必须用 `source` 在当前终端进程执行才能修改 `PATH`。
   * `sourcr` 拼写错误及 `./venv`（斜杠和点写反，应为 `.venv`）导致找不到文件。
2. **`PyYAML` 导入报错**：写成 `from PyYAML import yaml` 被 Pylance 报错 `reportMissingImports`，安装包名与代码 `import` 名不同，直接 `import yaml` 即可。
3. **方法漏加括号 `()`（踩了两次）**：
   * `path.is_file` 和 `path.suffix.lower` 不加括号拿到的是**方法对象本身**而非返回值，导致 `.lower == ".json"` 永远为 `False`（`.json` 文件意外走进了 `yaml.safe_load` 分支）。
4. **Pylance 变量未绑定提示（`reportPossiblyUnboundVariable`）**：
   * 在 `match/case` 或 `try/except` 内部才给 `data` 赋值时，若存在未覆盖路径或未退出的异常分支，编辑器会报 `data` 可能未定义；养成先初始化 `data = None` 的习惯即可避免。
5. **参数越界与字段校验细节**：
   * 没传参时 `sys.argv[1]` 会报 `IndexError: list index out of range`（越界异常，非 C++ 段错误），必须先检查 `len(sys.argv) < 2`。
   * `re.fullmatch` 前需先用 `isinstance(..., str)` 防数字类型崩溃；`port` 需补齐 `1 <= port <= 65535` 范围限制；报错统一走 `file=sys.stderr`。
   * 笔记代码段中 `form pathlib import Path` 拼写笔误已修正为 `from`。
   * *设计取舍记录*：当前缺少必填 key 时直接 `sys.exit(1)`（Fail-fast），因此缺 key 时不会继续校验其余已有字段；对于反复跑直到通过的 CLI 检查脚本可接受。


---

## 四、今日勘误与踩坑复盘

1. **激活虚拟环境连续手滑**：
   * 直接执行 `.venv/bin/activate` 报 `Permission denied`：该脚本刻意不给 `+x` 权限，强制用户必须用 `source` 在当前终端进程执行才能修改 `PATH`。
   * `sourcr` 拼写错误及 `./venv`（斜杠和点写反，应为 `.venv`）导致找不到文件。
2. **`PyYAML` 导入报错**：写成 `from PyYAML import yaml` 被 Pylance 报错 `reportMissingImports`，安装包名与代码 `import` 名不同，直接 `import yaml` 即可。
3. **方法漏加括号 `()`（踩了两次）**：
   * `path.is_file` 和 `path.suffix.lower` 不加括号拿到的是**方法对象本身**而非返回值，导致 `.lower == ".json"` 永远为 `False`（`.json` 文件意外走进了 `yaml.safe_load` 分支）。
4. **Pylance 变量未绑定提示（`reportPossiblyUnboundVariable`）**：
   * 在 `match/case` 或 `try/except` 内部才给 `data` 赋值时，若存在未覆盖路径或未退出的异常分支，编辑器会报 `data` 可能未定义；养成先初始化 `data = None` 的习惯即可避免。
5. **参数越界与字段校验细节**：
   * 没传参时 `sys.argv[1]` 会报 `IndexError: list index out of range`（越界异常，非 C++ 段错误），必须先检查 `len(sys.argv) < 2`。
   * `re.fullmatch` 前需先用 `isinstance(..., str)` 防数字类型崩溃；`port` 需补齐 `1 <= port <= 65535` 范围限制；报错统一走 `file=sys.stderr`。
   * 笔记代码段中 `form pathlib import Path` 拼写笔误已修正为 `from`。
   * *设计取舍记录*：当前缺少必填 key 时直接 `sys.exit(1)`（Fail-fast），因此缺 key 时不会继续校验其余已有字段；对于反复跑直到通过的 CLI 检查脚本可接受。