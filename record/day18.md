# Day 18 (2026-12-18) - 开源项目摸底、Python 虚拟环境底层原理与 `pytest` 排障

> 今日目标：完成 W04 开源社区摸底，选定首个长期跟进的纯 Python 开源主力库（`simonw/llm`），并在本地独立虚拟环境中完整跑通安装与 `pytest` 测试流程。

---

## 一、开源项目筛选与定案

### 1. GitHub 精准筛选公式
为了避开归档仓库、无人维护库以及现阶段依赖 K8s/GPU/Docker 集群的重型基础设施，使用仓库级过滤语法：
```text
language:python archived:false stars:1000..25000 pushed:>2026-11-01 good-first-issues:>2 (cli OR llm OR tool) -kubernetes -k8s -docker
```
* **`archived:false`**：排除已归档停止维护的项目（如 `intel/cve-bin-tool`）。
* **`-linked:pr`**（用于 Issue 搜索）：排除已经关联 PR 排队合并、但尚未指派 `assignee` 的 Issue。
* **阶段性收藏清单**：
  * **中远期（学完 Docker/K8s/Prometheus 后回访）**：`skypilot-org/skypilot`（AI Infra / K8s 算力调度）、`robusta-dev/robusta`（K8s + Prometheus + AI 告警运维）。
  * **近期主力练手库**：**[`simonw/llm`](https://github.com/simonw/llm)**（纯 Python CLI + LLM 插件生态，本地无 GPU/K8s 即可运行全套测试，代码目录清晰）。

### 2. 拉取源码与认清项目“地图文件”
```bash
mkdir -p ~/projects && cd ~/projects
git clone https://github.com/simonw/llm.git
cd llm
ls -la
```
接手陌生开源项目时优先看的 4 类入口文件：
* `AGENTS.md` / `CONTRIBUTING.md` / `Justfile`：开发规范、依赖安装与测试/Lint 命令。
* `pyproject.toml`：现代 Python 项目的法定总配置文件（元数据、核心依赖、开发分组、CLI 入口）。
* `llm/`：核心源码目录（`cli.py`、`models.py`、`logs.py`、`templates.py`、`tools.py`、`plugins.py`、`errors.py` 等，模块边界清晰）。
* `tests/`：单元测试与回归测试目录。

---

## 二、Python 虚拟环境（`venv`）底层原理

### 1. 创建隔离环境
Ubuntu/Debian 默认将 `venv` 模块拆分为独立系统包，首次使用需先安装对应版本包：
```bash
sudo apt update && sudo apt install -y python3.12-venv
python3 -m venv .venv
```

`python3 -m venv .venv` 一次性在当前目录创建 `.venv/` 文件夹，核心由三部分组成：
1. **`.venv/bin/`（集成入口）**：存放指向系统 `/usr/bin/python3.12` 的软链接，以及专属于当前环境的 `pip`、`pytest`、`activate` 等可执行入口。
2. **`.venv/lib/python3.12/site-packages/`（私有工具仓库）**：之后在激活状态下安装的第三方库全部存放在此，与系统全局 Python 完全隔离。
3. **`.venv/pyvenv.cfg`（局部配置）**：告诉从 `.venv/bin/python3` 启动的 Python 解释器优先加载当前 `.venv` 下的第三方库，不污染系统环境。

### 2. 激活与退出
```bash
source .venv/bin/activate   # 激活（终端提示符前缀出现 (.venv)）
deactivate                  # 退出并还原环境变量
```
* **为什么必须用 `source`**：直接运行脚本会启动子 Shell，环境变量在子 Shell 退出后即失效；`source` 在**当前终端进程**中直接执行，才能修改当前会话的 `PATH`。
* **激活本质**：将 `.venv/bin` 插入环境变量 `PATH` 的最前面，使系统敲入 `python3`、`pip`、`pytest` 时优先命中局部软链接入口。可用 `which python3 pip pytest` 与 `echo $PATH` 验证。

---

## 三、现代 Python 依赖安装：`pyproject.toml` 与 `-e`

```bash
pip install --upgrade pip
pip install -e . --group dev
```

1. **为什么不用 `-r requirements.txt`**：
   `requirements.txt` 仅列出纯文本第三方包；现代项目通过 `pyproject.toml` 统一管理。当 `pip install` 传入项目路径（`.` 表示当前目录）时，会自动读取当前目录下的 `pyproject.toml`：
   * **`dependencies = [...]`**：自动安装运行核心依赖（如 `click`、`openai>3`、`pydantic`、`PyYAML` 等）。
   * **`--group dev`**：读取 `[dependency-groups]` 下的 `dev = [...]` 分组，安装开发者所需的测试与检查工具（如 `pytest`、`ruff`、`black`、`mypy`）。
   * **`[project.scripts]`**：如 `llm = "llm.cli:cli"`，安装时自动在 `.venv/bin/` 生成 `llm` 命令入口。
2. **`-e`（`--editable`，可编辑安装）**：
   * 不加 `-e` 相当于 `cp` 复制一份源码到 `site-packages/`，修改本地源码后不会生效。
   * 加上 `-e` 相当于建立**指向当前源码目录的路径索引/链接**，修改 `llm/` 下任意代码后保存即可直接运行 `llm` 或 `pytest` 验证，本地开发调试默认加 `-e`。

---

## 四、`pytest` 实战运行与报错阅读方法

### 1. 常用运行方式
```bash
pytest                                              # 全量测试（首次耗时较长：3 failed, 1614 passed in 416.16s）
pytest -q tests/test_llm.py                         # 仅跑核心测试文件（80 passed in 21.38s）
pytest -q --tb=short tests/test_openai_responses.py # 安静模式 + 简短回溯（3 failed, 87 passed in 3.17s）
pytest -vv --tb=short -k 函数名 测试文件.py           # -vv 展开完整断言 diff，-k 精准定位单个用例
```

### 2. 拆解 `pytest` 断言失败输出
```text
__________ test_responses_web_search_request_and_result_capture __________
tests/test_openai_responses.py:250: in test_responses_web_search_request_and_result_capture
    assert json.loads(message.parts[1].output) == results
E   AssertionError: assert [...] == [...]
```
* **报错位置**：精确到文件名与行号（`tests/test_openai_responses.py:250`）。
* **左右对照**：对照 `assert 左 == 右`，`E AssertionError` 中等号**左边是代码实际输出**，**右边是测试预期值**。
* **切忌靠折叠输出盲猜**：当提示 `...Full output truncated, use '-vv' to show` 时，务必加 `-vv` 展开完整对比。展开后确认本次 3 条失败均是因为 `pyproject.toml` 仅约束 `"openai>3"`，新版 `openai` SDK 响应模型多了 4 个值为 `None` 的可选字段（`image_height`、`image_width`、`thumbnail_height`、`thumbnail_width`），属于上游依赖小版本差异，本地开发环境已正常可用。

---

## 五、今日踩坑与笔记

1. **Ubuntu 系统缺少 `python3.12-venv`**：报错 `ensurepip is not available` 时，安装 `python3.12-venv` 后需删掉此前残缺的 `.venv` 目录再重新创建。
2. **本地与远端边界隔离**：在 `ops-journey` 仓库的 `.gitignore` 中新增了仅本地留存的记录文件，提交前需用 `git status -s` 确认敏感或私密文件未被追踪。
