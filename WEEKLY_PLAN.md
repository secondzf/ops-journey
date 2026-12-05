# 运维与 AI 工程化周计划（2026.12.01 – 2029.03）

> **执行基准**：每天投入 **1–2 小时**（每周 **7–14 小时**），不设整月空档期；春节或考试周可降为每天 30 分钟轻量复盘，保持不断档。  
> **记录规范**：每日实操记录写入 `record/dayXX.md`，脚本沉淀到 `scripts/`，故障复盘写入 `postmortems/`；每周日用 15 分钟勾选本周验收项。

---

## 全局阶段总览

| 阶段 | 时间范围 | 周次 | 核心目标 |
| :--- | :--- | :--- | :--- |
| **Phase 1：地基期** | 2026.12 – 2027.03 | W01 – W17 | Linux 排障、Bash/Python 自动化、云服务器安全、Nginx/HTTPS、数据库与系统故障演练 |
| **Phase 2：项目与自动化期** | 2027.04 – 2027.07 | W18 – W35 | Docker/Compose、FastAPI+LLM 主项目、GitHub Actions CI/CD、Prometheus/Grafana/Langfuse 监控压测 |
| **Phase 3：云原生期** | 2027.08 – 2027.12 | W36 – W56 | AWS 核心与成本安全、Terraform IaC、Kubernetes（kind/k3s）、架构文档与作品集收口 |
| **Phase 4：求职与深化期** | 2028.01 – 2029.03 | W57 – W122 | 云认证（可选 AWS SAA）、日本 29 卒/国内 29 届实习与校招、Ansible/GitOps 补强、语言与毕业过渡 |

---

## Phase 1：Linux、网络与自动化地基（W01 – W17）

### 第 1 个月：Linux 核心与 Bash 实战（2026.12）

#### W01（2026-12-01 ~ 2026-12-06）：系统体检、权限与进程基础
- **已归档完成（Day 01 – Day 05）**：
  - [x] `2026-12-01 (Day 01)`：主机信息、CPU/内存/磁盘、端口 `ss -tulnp`、网卡 `ip a`、`syslog`、`dmesg` 排查（解决 WSL NTFS 压缩警告）、`du`、`ps -ef`（见 `record/day01.md`）
  - [x] `2026-12-02 (Day 02)`：目录与文件管理（`mkdir`/`touch`/`mv`）、`ls -lah` 权限拆解、`chmod +x/-x`、Shebang 与 `$(...)` 命令替换、后台 `&` + `grep [s]leep` + `kill`、WSL2 镜像网络与 GitHub SSH 443 穿透，产出 `scripts/health-check.sh` 与 `scripts/day02review.sh`（见 `record/day02.md`）
  - [x] `2026-12-03 (Day 03)`：`/etc`、`/var/log`、`/proc` 目录巡检、`which`/`stat`/`find`（`-name/-type/-size/-mtime/-perm`）、配置 `.gitignore` 保护密码文件，通关 **Bandit Level 0–4**（见 `record/day03.md`）
  - [x] `2026-12-04 (Day 04)`：`id`/`groups`、`/etc/passwd` 与 `/etc/group`、`umask`/`chown`/`sudo -l`、`file` 识别真实类型、全盘 `find -user`，通关 **Bandit Level 5–7**（见 `record/day04.md`）
  - [x] `2026-12-05 (Day 05)`：`jobs`/`fg`/`bg`、`pgrep`/`pkill`、`kill -15` vs `kill -9`（冻结进程信号验证）、`nohup`；通关 **Bandit Level 8**，并提前开启 W02 文本统计基础（`cut`/`sort`/`uniq`/`wc`/`grep -i/-v/-n/-c/-E`）
- **本周收尾内容（Day 06）**：
  - 整理 `record/day05.md`（可含 Day 05–06 内容）并复习 W01 全部核心命令
  - 配合 W02 的 `strings` / `base64` 顺手推进 Bandit Level 9–10
- **本周目标（修订版）**：
  - [x] 看到任何权限报错（`Permission denied`）能通过 `ls -l`/`stat` 和 `id` 在 1 分钟内定位原因
  - [x] 独立完成 **Bandit Level 0–7** 并在 `record/` 记下用到的命令（实际已打通至 Level 8）
  - [ ] 补齐本周最后一份复盘记录 `record/day05.md` / `day06.md`，完成 W01 零笔记自测

#### W02（2026-12-07 ~ 2026-12-13）：文本三剑客、管道重定向与 Bandit 进阶
- **已先行完成**：
  - [x] `cut`、`sort`、`uniq`、`wc`、`grep`（`-i/-v/-E/-n/-c`）日志统计与 **Bandit Level 8**
- **本周继续接触**：
  - 输入输出重定向（`>`、`>>`、`2>&1`、`/dev/null`）与 `strings`、`base64`、`tr`、压缩归档（`tar`/`gzip`）
  - `sed`（替换、删行、只改匹配行）与 `awk`（按列提取、条件过滤、简单求和）
  - 实战游戏：OverTheWire **Bandit 第 9–15 关**（匹配文本处理、编码、压缩与本地端口连接）
- **本周目标**：
  - [ ] 能用一条管道命令从 `/var/log/syslog` 统计出现次数最多的 Top 10 关键词或报错模块
  - [ ] 升级 `scripts/health-check.sh`：增加阈值判断（如内存可用率或磁盘使用率超 80% 输出警告）
  - [ ] 完成 **Bandit Level 9–15**

#### W03（2026-12-14 ~ 2026-12-20）：systemd 服务管理、日志与定时任务
- **接触内容**：
  - `systemd` 核心操作：`systemctl status/start/stop/restart/enable/daemon-reload`
  - 自己编写一个最简 `.service` unit 文件托管后台脚本
  - `journalctl` 排查服务日志（`-u`、`-f`、`--since`、`-p err`）
  - 定时任务：`crontab -e` 语法与 `systemd timer` 对比；软链接 `ln -s` 与硬链接、`df -i`（inode 概念）
  - 实战延伸：Bandit 第 21–24 关（`cron` 定时任务专项）
- **本周目标**：
  - [ ] 亲手把一个死循环或定时心跳脚本注册成 `systemd` 服务，并模拟挂掉后自动拉起（`Restart=always`）
  - [ ] 配通一条 `cron` 任务，让 `health-check.sh` 每小时把输出追加到日志文件并能通过日志验证执行成功

#### W04（2026-12-21 ~ 2026-12-27）：Bash 脚本工程化
- **接触内容**：
  - Bash 变量、引号区别（单双引号）、数组、条件测试 `[[ ... ]]`、`for/while` 循环、函数与参数（`$1`、`$@`、`$?`）
  - 脚手架安全选项：`set -euo pipefail`、临时文件清理 `trap`、ShellCheck 静态检查
- **本周目标（交付 3 个实用运维脚本到 `scripts/`）**：
  - [ ] 脚本 1：日志高频 IP / 状态码统计脚本（支持传参指定日志路径）
  - [ ] 脚本 2：磁盘/内存巡检告警脚本（退出码规范：正常 0，告警非 0）
  - [ ] 脚本 3：指定目录旧日志自动打包归档并清理超过 N 天的文件

---

### 第 2 个月：Git 进阶与 Python 运维自动化（2026.12 末 – 2027.01）

#### W05（2026-12-28 ~ 2027-01-03）：Git 协作流 + Python 起步
- **接触内容**：
  - Git 常用救火操作：`branch`、`merge`、冲突解决、`git log --oneline --graph`、`stash`、`revert` vs `reset`
  - Python 环境隔离：`python3 -m venv`（或 `uv`）、`pip`、`requirements.txt`
  - Python 基础：变量、字符串处理、列表/字典/集合、条件循环、函数
- **本周目标**：
  - [ ] 本仓库能熟练用独立分支练习修改再合并回 `main`
  - [ ] 在虚拟环境中写完 3 个 Python 小练习（如格式化读取系统信息、解析 key=value 配置文件）

#### W06（2027-01-04 ~ 2027-01-10）：Python 文件处理、正则与结构化配置
- **接触内容**：
  - `pathlib` 路径操作、上下文管理器 `with open(...)`、大文件逐行读取（避免 OOM）
  - 正则模块 `re` 匹配日志行；`json`、`csv`、`PyYAML` 读写配置文件
- **本周目标**：
  - [ ] 用 Python 重写一个日志分析 CLI 工具：输入模拟 Nginx 访问日志，输出 JSON/终端表格报告（PV、UV、Top IP、4xx/5xx 比例）

#### W07（2027-01-11 ~ 2027-01-17）：Python 调用系统与网络探活
- **接触内容**：
  - `subprocess.run` 执行系统命令并捕获标准输出/退出码
  - `argparse` 制作标准命令行工具（`--url`、`--timeout`、`--interval`）
  - `requests` 库：HTTP GET/POST、状态码、超时控制、请求头
- **本周目标**：
  - [ ] 写一个“服务健康探活工具”：定时请求指定 HTTP 接口与端口，记录响应耗时，连续失败 3 次判定异常

#### W08（2027-01-18 ~ 2027-01-24）：Python 健壮性、测试与告警联动
- **接触内容**：
  - 异常处理（`try/except` 精确捕获）、`logging` 模块（同时输出控制台和轮转文件）
  - 环境变量与敏感信息隔离（`os.getenv` + `python-dotenv`）
  - `pytest` 入门：为日志解析和探活逻辑写单元测试
- **本周目标**：
  - [ ] 给 W07 的探活工具接入 Webhook 告警（Discord/Slack/飞书任选其一），并保证核心逻辑有 5+ 个 `pytest` 通过的测试用例

#### W09（2027-01-25 ~ 2027-01-31）：Python 运维工具收口与月度复盘
- **接触内容**：
  - 将 1 月写的所有脚本整理进独立目录，加上 `README`、依赖清单和 `ruff` 代码规范检查
  - 补强薄弱点（正则/字典嵌套/Git 操作）
- **本周目标**：
  - [ ] 输出 1 月复盘文章：对比 Bash 和 Python 分别适合处理哪些运维场景

---

### 第 3 个月：网络排障、云服务器上线与 HTTPS（2027.02）

#### W10（2027-02-01 ~ 2027-02-07）：网络排障基本功（春节期间保持轻量实操）
- **接触内容**：
  - TCP/IP 分层、IP/子网掩码/端口、TCP 三次握手与 `TIME_WAIT`/`CLOSE_WAIT`
  - 排障命令全套：`ping`、`traceroute`/`mtr`、`dig`/`nslookup`、`curl -v` / `curl -I`、`nc -zv`
  - 抓包入门：`sudo tcpdump -i any port 80 -nn` 观察 HTTP 请求往返
- **本周目标**：
  - [ ] 画出“浏览器输入域名打不开页面”的 6 层排查流程图（本地网卡 → DNS → 防火墙 → 端口监听 → Nginx → 后端进程）

#### W11（2027-02-08 ~ 2027-02-14）：购买云服务器与安全加固
- **接触内容**：
  - 选购一台入门级 Linux 云服务器（Ubuntu 24.04），了解控制台安全组规则
  - 基础安全加固：创建普通 sudo 用户、配置 SSH 公钥登录、关闭 root 密码登录、修改 `~/.ssh/config` 别名直连
  - 系统防火墙 `ufw` 最小开放端口 + 安装配置 `fail2ban` 防 SSH 暴力破解
- **本周目标**：
  - [ ] 本机仅靠 `ssh my-vps` 免密登录普通用户；用另一台终端验证 root 和密码登录均已被拒绝
  - [ ] 查看 `/var/log/auth.log` 观察公网扫描记录，确认 `fail2ban` 正常工作

#### W12（2027-02-15 ~ 2027-02-21）：Nginx 反向代理与 HTTPS 全链路
- **接触内容**：
  - 在云服务器上部署一个最简 FastAPI/Flask Hello 服务，并用 `systemd` 守护
  - Nginx 核心配置：`server_name`、`location`、`proxy_pass`、常见转发头（`Host`、`X-Real-IP`、`X-Forwarded-For`）、`nginx -t`
  - 域名 DNS A 记录解析 + `certbot` 申请 Let's Encrypt 免费 SSL 证书并验证自动续期
- **本周目标**：
  - [ ] 通过 `https://你的域名` 正常访问后端应用，浏览器显示安全锁标志，HTTP 自动 301 跳转 HTTPS

#### W13（2027-02-22 ~ 2027-02-28）：故障注入演练与复盘
- **接触内容**：
  - 故意制造至少 3 类经典线上故障并盲排恢复：
    1. 502 Bad Gateway（后端服务挂掉或端口写错）
    2. 403/Permission Denied（Nginx 静态目录权限或运行用户问题）
    3. 连接超时（`ufw` 或云安全组误封 443/后端端口）
- **本周目标**：
  - [ ] 在 `postmortems/` 目录下写出 **3 篇标准故障复盘**（现象 → 排查命令与证据 → 根因 → 修复步骤 → 预防措施）

---

### 第 4 个月：数据库、存储极限与 Phase 1 考核（2027.03）

#### W14（2027-03-01 ~ 2027-03-07）：PostgreSQL 运维基础
- **接触内容**：
  - PostgreSQL 安装、目录结构、核心配置（`postgresql.conf`、`pg_hba.conf`）
  - `psql` 命令行、创建独立业务用户与库、最小权限授权、索引基础与 `EXPLAIN` 初探
- **本周目标**：
  - [ ] 能独立创建仅供本地/指定网段访问的数据库账号，并验证未授权连接被正确拦截

#### W15（2027-03-08 ~ 2027-03-14）：数据库备份恢复与 Redis 基础
- **接触内容**：
  - `pg_dump` / `pg_restore` 逻辑备份，以及**必须验证恢复可用性**的演练
  - Redis 基础：持久化机制（RDB vs AOF）、`maxmemory` 淘汰策略、绑定监听安全（禁止公网裸奔无密码 6379）
- **本周目标**：
  - [ ] 写一个定时备份 Postgres 的脚本并验证：删掉测试表后能从备份文件完整还原数据

#### W16（2027-03-15 ~ 2027-03-21）：日志轮转与系统极限排障
- **接触内容**：
  - 配置 `/etc/logrotate.d/` 实现自定义应用日志按天/按大小切割压缩
  - 本地实验环境演练 3 种致命故障：磁盘空间写满（发现大文件或被删但仍被进程占用的句柄 `lsof | grep deleted`）、inode 耗尽、内存吃紧触发 OOM（查看 `dmesg`）
- **本周目标**：
  - [ ] 掌握 `du`、`df`、`lsof`、`free`、`vmstat`/`iostat` 联用定位资源瓶颈

#### W17（2027-03-22 ~ 2027-03-28）：Phase 1 综合演练与面试梳理
- **接触内容**：
  - 模拟考核：从零把一台新虚拟机初始化 → 加固 → 起 Python 服务 + Postgres + Nginx HTTPS + 备份脚本
  - 整理 Phase 1 面试高频题（Linux 启动/权限/进程/TCP 与 HTTP/HTTPS 握手/常见 502、504 原因）
- **本周目标**：
  - [ ] 形成自己的第一份《Linux 与网络排障速查手册》并提交 GitHub

---

## Phase 2：容器化、主项目与工程自动化（W18 – W35）

### 第 5 个月：Docker 与 Docker Compose 精通（2027.04）

#### W18（2027-03-29 ~ 2027-04-04）：Docker 核心机制与基础命令
- **接触内容**：Docker Engine 安装（WSL2 / 云主机）、镜像 vs 容器、容器生命周期（`run/exec/logs/inspect/rm`）、端口映射、环境变量注入
- **本周目标**：
  - [ ] 理解镜像分层缓存机制，能熟练进入容器内抓日志、查进程与环境变量

#### W19（2027-04-05 ~ 2027-04-11）：Dockerfile 最佳实践与镜像优化
- **接触内容**：`FROM/WORKDIR/COPY/RUN/CMD/ENTRYPOINT` 区别、`.dockerignore`、多阶段构建（Multi-stage build）、镜像瘦身、使用非 root 用户运行容器
- **本周目标**：
  - [ ] 把 1 月写的 Python 工具或简单 FastAPI 服务打包成镜像，镜像体积比朴素单阶段构建缩小 40%+ 且非 root 运行

#### W20（2027-04-12 ~ 2027-04-18）：Docker 存储卷与网络隔离
- **接触内容**：Bind Mount vs Named Volume 区别、数据持久化防误删、Bridge/Host/Custom Network 原理、容器间通过服务名 DNS 互通
- **本周目标**：
  - [ ] 容器化跑起 Postgres + Redis，删除并重建数据库容器后验证数据完好无损

#### W21（2027-04-19 ~ 2027-04-25）：Docker Compose 多服务编排
- **接触内容**：`compose.yaml` 编写、`depends_on` + `healthcheck` 健康依赖、`.env` 分离、只暴露网关端口不暴露数据库端口
- **本周目标**：
  - [ ] 一条 `docker compose up -d` 拉起 Web + Postgres + Redis + Nginx 全套服务并成功联调

---

### 第 6 个月：主项目落地——可控、可运维的 AI 服务（2027.05）

> **定位原则**：AI 只是业务载体，核心展现**工程稳定性、安全隔离与资源控制**。

#### W22（2027-04-26 ~ 2027-05-02）：FastAPI 后端与 LLM API 集成
- **接触内容**：FastAPI 基础路由、Pydantic 参数校验、异步调用外部 LLM API（OpenAI 兼容接口）、API Key 安全注入
- **本周目标**：
  - [ ] 跑通基础对话/问答接口，支持流式或标准 JSON 返回，敏感 Key 全走环境变量

#### W23（2027-05-03 ~ 2027-05-09）：向量检索（pgvector）与持久化集成
- **接触内容**：启用 Postgres `pgvector` 扩展、文档切分与 Embedding 入库、简单 RAG 问答流程（若无本地 GPU，直接调用 Embedding API）
- **本周目标**：
  - [ ] 能上传少量运维文档/Markdown 笔记，通过接口完成基于知识库的准确问答，数据持久化到数据库

#### W24（2027-05-10 ~ 2027-05-16）：Redis 缓存、限流与防刷
- **接触内容**：Redis 缓存高频相同查询结果（省 Token 与降延迟）、基于 IP/用户的令牌桶或固定窗口限流中间件
- **本周目标**：
  - [ ] 验证重复提问命中 Redis 缓存时毫秒级响应；超频请求稳定返回 `429 Too Many Requests`

#### W25（2027-05-17 ~ 2027-05-23）：生产级工程特性补齐
- **接触内容**：`/healthz`（检查 DB + Redis 连通性）与 `/readyz` 接口、结构化 JSON 日志（含 `request_id`、耗时、Token 数）、LLM API 超时控制与指数退避重试、优雅停机（SIGTERM）
- **本周目标**：
  - [ ] 容器收到 `docker stop` 时能处理完正在进行的请求再退出，不直接断联报错

#### W26（2027-05-24 ~ 2027-05-30）：主项目线上部署与文档完善
- **接触内容**：将整套 Compose 架构部署到云服务器，配 Nginx 反代、HTTPS、CORS 与请求体大小限制；编写项目主页 `README.md` 与环境变量示例 `.env.example`
- **本周目标**：
  - [ ] 任何人照着你的 `README.md` 能在 5 分钟内用一条命令在本地/服务器复现整套服务

---

### 第 7 个月：CI/CD 自动化流水线与质量门禁（2027.06）

#### W27（2027-05-31 ~ 2027-06-06）：GitHub Actions 入门与 CI 门禁
- **接触内容**：Workflow YAML 语法（`on`、`jobs`、`steps`）、缓存依赖、自动运行 `ruff` 代码规范检查与 `pytest` 单元测试
- **本周目标**：
  - [ ] 每次向 `main` 提交 PR 或 push，自动跑完 lint + 测试；故意写错一个测试确认流水线正确拦截失败

#### W28（2027-06-07 ~ 2027-06-13）：自动构建镜像并推送到 GHCR
- **接触内容**：Docker Buildx 缓存加速、镜像标签策略（`latest` + Git commit SHA）、推送到 GitHub Container Registry（GHCR）
- **本周目标**：
  - [ ] CI 通过后自动产出一个带 commit SHA 标签的可拉取镜像

#### W29（2027-06-14 ~ 2027-06-20）：CD 自动部署与 Secrets 管理
- **接触内容**：GitHub Secrets 存服务器 SSH 私钥与部署配置、Actions 通过 SSH 触发远端 `docker compose pull && up -d`、清理悬空旧镜像
- **本周目标**：
  - [ ] 改一行接口返回信息并 `git push`，2–3 分钟内线上环境自动完成无感/短停机更新

#### W30（2027-06-21 ~ 2027-06-27）：部署后冒烟测试与一键回滚
- **接触内容**：部署完成后自动请求 `/healthz` 做 Smoke Test；编写回滚工作流/脚本（指定上一版本 commit SHA 秒级回退）
- **本周目标**：
  - [ ] 演练一次“推入错误配置导致 `/healthz` 失败 → 自动触发告警并执行一键回滚到上一稳定版本”

---

### 第 8 个月：可观测性、AI 指标监控与压测（2027.07）

#### W31（2027-06-28 ~ 2027-07-04）：Prometheus 指标体系搭建
- **接触内容**：Pull 模式原理、部署 Prometheus + `node_exporter`（主机资源）+ `cAdvisor`（容器资源）、FastAPI 暴露 `/metrics`（QPS、P95/P99 延迟、5xx 错误率）
- **本周目标**：
  - [ ] 在 Prometheus UI 中能查到 CPU、内存、磁盘、容器状态以及应用 HTTP 延迟指标

#### W32（2027-07-05 ~ 2027-07-11）：Grafana 看板可视化
- **接触内容**：PromQL 常用查询（`rate()`、`histogram_quantile()`）、配置 Grafana 面板（主机监控大盘 + 应用四黄金指标：延迟/流量/错误/饱和度）
- **本周目标**：
  - [ ] 完成一张清晰的 Grafana 监控大盘并导出 JSON 配置纳入 Git 仓库备份

#### W33（2027-07-12 ~ 2027-07-18）：Alertmanager 告警实战
- **接触内容**：编写 Prometheus Alert Rules（如容器宕机 > 1min、5xx 错误率 > 5%、磁盘 > 85%）、配置 Alertmanager 路由与静默并推送到消息群
- **本周目标**：
  - [ ] 手动停掉一个业务容器，能在 1–2 分钟内手机/电脑收到准确告警，恢复后收到 Resolved 通知

#### W34（2027-07-19 ~ 2027-07-25）：AI 链路观测（Langfuse / OpenTelemetry）
- **接触内容**：部署或接入 Langfuse（或 OTel Tracing），记录每次 LLM 调用的 Prompt、耗时、Token 消耗、成本估算和报错堆栈
- **本周目标**：
  - [ ] 能在面板上清晰看到不同接口的 Token 费用分布和慢请求 Trace

#### W35（2027-07-26 ~ 2027-08-01）：全链路压测与瓶颈复盘
- **接触内容**：使用 `k6` 或 `locust` 对主项目做并发压测（Mock LLM 延迟以测出网关/DB/Redis 真实并发上限）
- **本周目标**：
  - [ ] 输出《主项目压测与可观测性实战复盘》（含 Grafana 截图、瓶颈定位、调优前后对比数据）

---

## Phase 3：公有云、IaC 与 Kubernetes（W36 – W56）

### 第 9 个月：AWS 核心与云安全成本控制（2027.08）

#### W36（2027-08-02 ~ 2027-08-08）：AWS 账号安全防线与 IAM
- **接触内容**：Root 账号启用 MFA、创建日常管理员 IAM User、配置 **AWS Budgets 预算告警（如超过 \$5 邮件报警）**、IAM Role 与最小权限 Policy 原则
- **本周目标**：
  - [ ] 彻底封存 Root 账号，日常操作全走 IAM + MFA，预算告警测试生效

#### W37（2027-08-09 ~ 2027-08-15）：VPC 网络架构实战
- **接触内容**：CIDR 规划、VPC、公有子网 vs 私有子网、Internet Gateway、Route Table、Security Group（有状态）vs NACL（无状态）
- **本周目标**：
  - [ ] 手工画出并在 AWS 建出“公有子网放跳板机/ALB，私有子网放数据库”的经典隔离网络

#### W38（2027-08-16 ~ 2027-08-22）：EC2、S3、RDS 上云部署
- **接触内容**：EC2 启动与实例角色（不用死 AK/SK）、S3 桶策略与生命周期归档、RDS PostgreSQL 私有部署、主项目跑通上云
- **本周目标**：
  - [ ] 成功把主项目跑在 AWS 上，应用通过内网连接 RDS，静态/备份文件存进 S3

#### W39（2027-08-23 ~ 2027-08-29）：CloudWatch 与资源清零复盘
- **接触内容**：CloudWatch Logs 收集、基础费用账单分析、养成“实验完彻底删除 EC2/NAT/RDS/EIP”习惯
- **本周目标**：
  - [ ] 账单控制在极低/免费额度内，输出一篇 AWS 踩坑与架构笔记

---

### 第 10 个月：Terraform 基础设施即代码（2027.09）

#### W40（2027-08-30 ~ 2027-09-05）：Terraform 核心工作流
- **接触内容**：HCL 语法、Provider、Resource、Variable/Output、`terraform init/plan/apply/destroy`、State 状态文件原理
- **本周目标**：
  - [ ] 用 Terraform 创建第一个 S3 Bucket 或单台 EC2，体验声明式管理与幂等性

#### W41（2027-09-06 ~ 2027-09-12）：用 Terraform 编排 VPC 与计算资源
- **接触内容**：用代码完整定义 VPC、子网、路由表、安全组与 EC2 实例（含 `user_data` 初始化脚本）
- **本周目标**：
  - [ ] `terraform apply` 后自动装好 Docker 并拉起环境

#### W42（2027-09-13 ~ 2027-09-19）：Terraform 编排 RDS、S3 与 IAM
- **接触内容**：在 Terraform 中加入 RDS、S3、IAM Role、敏感变量注入（禁止把密码提交 Git）
- **本周目标**：
  - [ ] 主项目所需全套云基础设施全部代码化

#### W43（2027-09-20 ~ 2027-09-26）：Terraform 模块化与远程 State
- **接触内容**：目录拆分与 `modules/` 复用、S3 远程存储 `tfstate` + 状态锁原理
- **本周目标**：
  - [ ] 基础设施代码结构整洁，支持 dev/prod 环境参数切换

#### W44（2027-09-27 ~ 2027-10-03）：销毁重建压力测试
- **接触内容**：从零创建 → 验证服务可用 → 完整 `terraform destroy` 清理（核对 AWS Console 无残留孤儿资源）
- **本周目标**：
  - [ ] 实现 10 分钟内全自动化“建云环境 → 部署主项目 → 销毁归零”

---

### 第 11–12 个月：Kubernetes 实战（2027.10 – 2027.11）

#### W45（2027-10-04 ~ 2027-10-10）：K8s 架构与本地集群搭建
- **接触内容**：Control Plane（apiserver/scheduler/controller-manager/etcd）与 Node（kubelet/kube-proxy）职责；本机 WSL2 装 `kind` 或 `k3s`；Pod、Deployment、ReplicaSet
- **本周目标**：
  - [ ] 跑通本地 K8s 集群，能用 YAML 创建 Deployment 并验证多副本自愈（删掉一个 Pod 自动拉起新 Pod）

#### W46（2027-10-11 ~ 2027-10-17）：Service 服务发现与 Ingress 流量入口
- **接触内容**：ClusterIP、NodePort、LoadBalancer 区别、CoreDNS 内部解析、部署 Ingress Controller（Nginx Ingress）
- **本周目标**：
  - [ ] 外部请求能通过 Ingress 域名路由转发到集群内 Pod

#### W47（2027-10-18 ~ 2027-10-24）：ConfigMap、Secret 与持久化存储
- **接触内容**：环境变量与配置文件挂载、Secret Base64 机制、PV/PVC 存储卷声明
- **本周目标**：
  - [ ] 在 K8s 中跑通带 PVC 持久化的 Postgres 与 Redis

#### W48（2027-10-25 ~ 2027-10-31）：主项目完整迁移上 K8s
- **接触内容**：编写主项目全套 K8s Manifests（Namespace、Deployment、Service、Ingress、ConfigMap、Secret、PVC）
- **本周目标**：
  - [ ] 整套 AI 服务在本地 K8s 集群内端到端跑通所有 API 功能

#### W49（2027-11-01 ~ 2027-11-07）：健康探针与资源限制
- **接触内容**：`startupProbe` / `livenessProbe` / `readinessProbe` 区别与配置、`requests` vs `limits`（CPU 节流与内存 OOMKilled）
- **本周目标**：
  - [ ] 模拟慢启动和内存泄漏，亲眼看到探针摘流与 `OOMKilled` 状态变化

#### W50（2027-11-08 ~ 2027-11-14）：HPA 自动扩缩容与发布回滚
- **接触内容**：部署 `metrics-server`、配置 `HorizontalPodAutoscaler`、滚动更新（`RollingUpdate` maxSurge/maxUnavailable）、`kubectl rollout status/history/undo`
- **本周目标**：
  - [ ] 压测触发 Pod 自动扩容；模拟发布坏镜像后用一条 `rollout undo` 秒级回滚

#### W51（2027-11-15 ~ 2027-11-21）：K8s 高频故障排查专练
- **接触内容**：刻意复现并排查 5 大经典故障：`ImagePullBackOff`、`CrashLoopBackOff`、`Pending`（资源不足/PVC 绑定失败）、Service 无 Endpoints（Label 不匹配）、Pod 内 DNS 解析失败
- **本周目标**：
  - [ ] 形成 `kubectl describe/logs/exec/events` 四步标准排障手顺，写出 2 篇 K8s 排障复盘

#### W52（2027-11-22 ~ 2027-11-28）：Helm / Kustomize 配置管理
- **接触内容**：了解 Helm Chart 目录结构或 Kustomize `base/overlays` 多环境管理方式，并尝试用 Helm 安装一套集群监控组件
- **本周目标**：
  - [ ] 能用 Kustomize 或 Helm 区分“本地测试配置”和“云上生产配置”

---

### 第 13 个月：作品集收口与认证摸底（2027.12）

#### W53（2027-11-29 ~ 2027-12-05）：架构可视化与项目大扫除
- **接触内容**：绘制完整的系统架构图与 CI/CD 流程图（Mermaid/Excalidraw）；整理所有仓库目录与代码规范
- **本周目标**：
  - [ ] 让人打开你的 GitHub 主页就能一眼看懂你的核心工程项目和架构深度

#### W54（2027-12-06 ~ 2027-12-12）：技术博客与复盘精选
- **接触内容**：精修 5 篇最具含金量的故障复盘/架构踩坑笔记（涵盖 Linux、Nginx/HTTPS、Docker/CI、Prometheus 监控、K8s/Terraform）
- **本周目标**：
  - [ ] 形成可附在简历上的技术博客或 GitHub Portfolio 链接

#### W55（2027-12-13 ~ 2027-12-19）：简历初稿与 JD 对标
- **接触内容**：拉取 20 份目标岗位 JD（日本 29 卒インフラ/SRE/AI 工程，或国内运维/云原生/SRE 校招实习），对照查漏补缺，写出第一版专业简历
- **本周目标**：
  - [ ] 简历上的每一条项目描述都能用“背景 → 动作 → 量化指标/结果”讲清楚

#### W56（2027-12-20 ~ 2027-12-26）：AWS SAA 摸底（或技术面试题第一轮）
- **接触内容**：做 1 套 AWS Solutions Architect Associate（SAA）模拟题定位云架构盲区（若不考证，则专注系统架构题与网络/Linux 深挖）
- **本周目标**：
  - [ ] 明确 2028 年初最后一块要补的技术拼图

---

## Phase 4：认证冲刺、求职实战、进阶与毕业（W57 – W122）

> 这一阶段跨度覆盖 **2028.01 – 2029.03**，实际节奏需配合**日本 29 卒选考时间线**与**国内 29 届实习/秋招节奏**动态微调。

### 2028.01 – 2028.02：认证收割与面试题库冲刺（W57 – W65）
- **W57（2027-12-27 ~ 2028-01-02）**：梳理全年笔记，定下 2028 上半年求职目标清单（目标企业/投递时间表）
- **W58–W60（2028-01-03 ~ 2028-01-23）**：AWS SAA 考点冲刺（高可用架构、多 AZ、混合云、安全合规、成本优化）+ 模拟卷刷到 80%+（不考证则改为每天刷 5 道 SRE 场景设计题）
- **W61（2028-01-24 ~ 2028-01-30）**：春节轻量期——模拟考试/复盘简历细节，保持每天 30–60 分钟手感
- **W62–W63（2028-01-31 ~ 2028-02-13）**：参加 AWS SAA 考试（目标拿证）；同步梳理 Linux 内核/网络/Docker/K8s/CI 面试问答库（中/英/日核心术语）
- **W64–W65（2028-02-14 ~ 2028-02-27）**：做 2–3 次模拟技术面试（讲清楚主项目架构、压测调优和 3 个经典排障案例）

### 2028.03 – 2028.06：黄金投递期（日本 29 卒本选考 / 国内暑期实习）+ 进阶技能补强（W66 – W82）
- **W66–W69（2028-02-28 ~ 2028-03-26）**：
  - 求职动作：日本 29 卒正式投递（ES/简历/SPI 或技术笔试）；国内同学同步投递大厂/中厂暑期运维/SRE 实习
  - 技术补强：**Ansible** 批量配置管理（Playbook、Inventory、Roles，自动化初始化多台服务器）
- **W70–W74（2028-03-27 ~ 2028-04-30）**：
  - 求职动作：高频面试期，每次面试后当天整理真题和没答好的知识点
  - 技术补强：**镜像与供应链安全**（`Trivy` 扫描容器漏洞接入 GitHub Actions、依赖漏洞检查）
- **W75–W78（2028-05-01 ~ 2028-05-28）**：
  - 求职动作：推进二面/终面或暑期实习入职准备
  - 技术补强：**GitOps 实践（ArgoCD）**——把 W48 的 K8s 部署升级为 Git 仓库驱动自动同步
- **W79–W82（2028-05-29 ~ 2028-06-25）**：
  - 目标达成节点：争取在夏初拿到实习 Offer 或日本 29 卒首批内定；若已有实习则全力在真实团队积累生产环境经验

### 2028.07 – 2028.11：国内秋招 / 工程深度打磨 / 毕业设计启动（W83 – W104）
- **W83–W91（2028-06-26 ~ 2028-08-27）**：
  - 若走国内校招：全力备战秋招提前批与实习转正答辩
  - 若已拿内定/走工程深化：做一次**多环境灾备与高可用演练**（如跨可用区模拟故障、蓝绿/金丝雀发布、Cloudflare/CDN + WAF 防护接入）
- **W92–W100（2028-08-28 ~ 2028-10-29）**：
  - 国内秋招正式批投递面试冲刺；或将“自动化云原生 AI 服务运维平台（Terraform + K8s + GitOps + 可观测性）”作为毕业设计课题开题与实现
- **W101–W104（2028-10-30 ~ 2028-11-26）**：
  - 确定最终 Offer 去向；推进毕业论文/毕设主体实验数据与压测对比图表收集

### 2028.12 – 2029.03：语言冲刺、毕设收尾与入职衔接（W105 – W122）
- **W105–W109（2028-11-27 ~ 2028-12-31）**：整理全部技术输出为个人知识库/博客专栏；若赴日就业，强化 IT 日语敬语、障害報告（故障汇报）与周会口语表达
- **W110–W114（2029-01-01 ~ 2029-02-04）**：完成毕业论文撰写与答辩演练；预习目标公司技术栈（如公司用 GCP/Azure/特定中间件则提前跑通 Hello World）
- **W115–W118（2029-02-05 ~ 2029-03-04）**：办理毕业材料、确认学位证与在留/入职档案手续；轻量复习运维核心工作流
- **W119–W122（2029-03-05 ~ 2029-04-01）**：顺利毕业，完成入职报到与新环境适应，开启正式工程师生涯！

---

## 本周与近期进度追踪（已归档至 Day 05）

- [x] **Day 01（12-01）**：系统体检、端口/网卡/日志排查 → `record/day01.md`
- [x] **Day 02（12-02）**：文件权限、`chmod`、Shebang、后台进程 → `record/day02.md`
- [x] **Day 03（12-03）**：核心目录、`which`/`stat`/`find`、Bandit 0–4 → `record/day03.md`
- [x] **Day 04（12-04）**：用户/组、`umask`/`chown`/`sudo -l`、`file`、Bandit 5–7 → `record/day04.md`
- [x] **Day 05（12-05）**：`jobs`/`fg`/`bg`/`pgrep`/`pkill`/`nohup`、Bandit 8、提前开启 `cut`/`sort`/`uniq`/`wc`/`grep`
- [ ] **Day 06（12-06）**：用 `strings` / `base64` 打通 Bandit 9–10，学习 W02 `sed` 与 `awk` 基础，整理 `record/day05.md` / `day06.md`
- [ ] **Day 07（12-07）**：**W01 七天总复习 + 不看笔记实战测验**，并升级 `scripts/health-check.sh` 阈值告警
