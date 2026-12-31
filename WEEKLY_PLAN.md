# 运维与 AI 工程化周计划（2026.12.01 – 2029.03，紧凑实战版）

> **执行基准**：每天投入 **1.5–2 小时**（每周 **10–14 小时**），不减任何核心知识点，顺畅压缩前置进度，将 **开源贡献 PR** 与 **语言/云认证节点** 无缝穿插进主线。  
> **记录规范**：每日实操记录写入 `record/dayXX.md`，脚本沉淀到 `scripts/`，故障复盘写入 `postmortems/`；每周日用 15 分钟勾选本周验收项。

---

## 全局阶段总览

| 阶段 | 时间范围 | 周次 | 核心目标 |
| :--- | :--- | :--- | :--- |
| **Phase 1：地基期** | 2026.12 – 2027.03 初 | W01 – W14 | Linux 排障、Bash/Python 自动化、**首个开源 PR**、网络/HTTPS、PostgreSQL/Redis 与故障演练 |
| **Phase 2：项目与自动化期** | 2027.03 – 2027.07 初 | W15 – W31 | Docker/Compose、FastAPI+LLM 主项目、CI/CD、Prometheus/Grafana/Langfuse 压测、**JLPT N2/N1 节点** |
| **Phase 3：云原生与进阶期** | 2027.07 – 2027.11 中 | W32 – W50 | AWS 核心与成本安全、Terraform IaC、Kubernetes（kind/k3s）、Ansible/Trivy/GitOps |
| **Phase 4：求职、开源与毕业** | 2027.11 中 – 2029.03 | W51 – W122 | 作品集、**AWS SAA + JLPT N1**、日本 29 卒/国内实习校招、**OSPP/GSoC**、毕设与入职衔接 |

---

## Phase 1：Linux、自动化、网络与数据库地基（W01 – W14）

### 第 1 个月：Linux 核心、三剑客与 Bash 工程化（2026.12）

#### W01（2026-12-01 ~ 2026-12-07）：系统体检、权限、进程与复盘（已完成）
- **已归档完成（Day 01 – Day 07）**：
  - [x] `Day 01 (12-01)`：主机信息、CPU/内存/磁盘、`ss -tulnp`、`ip a`、`syslog`、`dmesg`（解决 WSL NTFS 压缩）、`du`、`ps -ef` → `record/day01.md`
  - [x] `Day 02 (12-02)`：`mkdir`/`touch`/`mv`、`ls -lah` 权限、`chmod +x/-x`、Shebang、`$(...)`、后台 `&`/`kill`、WSL2 镜像网络与 SSH 443 → `record/day02.md`
  - [x] `Day 03 (12-03)`：`/etc`/`/var/log`/`/proc`、`which`/`stat`/`find`、`.gitignore` 隐私保护、Bandit 0–4 → `record/day03.md`
  - [x] `Day 04 (12-04)`：`id`/`groups`、`/etc/passwd` & `/etc/group`、`umask`/`chown`/`sudo -l`、`file`、Bandit 5–7 → `record/day04.md`
  - [x] `Day 05 (12-05)`：`jobs`/`fg`/`bg`/`pgrep`/`pkill`/`kill -15/-9`/`nohup`、Bandit 8、`cut`/`sort`/`uniq`/`wc`/`grep` → `record/day05.md`
  - [x] `Day 06 (12-06)`：`awk`、`sed` 与重定向、Bandit 9–10、建立每日勘误体系 → `record/day06.md`
  - [x] `Day 07 (12-07)`：W01 盲敲自测 + 升级 `scripts/health-check.sh` 阈值告警 → `record/day07.md`

#### W02（2026-12-07 ~ 2026-12-13）：三剑客深化、重定向专题与 `systemd` 起步
- **已完成（Day 08）**：
  - [x] `tr` 字符替换/删除、`tar`/`gzip`/`bzip2` 打包压缩、`cp`/`mkdir -p`、剥离 `[PID]` 统计 `syslog` Top 10 模块、**Bandit Level 11–12**
- **本周剩余内容（12-09 ~ 12-13）**：
  - **重定向与管道专题**：标准输入 `0` / 输出 `1` / 错误 `2`、`>` vs `>>`、`2>`、`2>&1`、`&>`、`/dev/null`、`tee`
  - **文本深化与模拟日志实战**：用模拟 Nginx 访问日志练习 `grep -rn`（递归搜目录）、`awk` 条件过滤与数值求和/均值、`sed -i.bak` 整行锚定精确改配置
  - **周末提前开启 W03**：`systemd` 与 `journalctl` 基础概念与日志查询
- **本周目标**：
  - [ ] 用一条管道从模拟 Nginx 日志统计出 Top 5 高频 IP、4xx/5xx 比例及总流量求和
  - [ ] 彻底分清 `>`、`>>`、`2>`、`2>&1`、`&>` 并写进 `dayXX.md`
  - [ ] 用 `systemctl status` 与 `journalctl -u` 查看过至少 2 个本地系统服务状态

#### W03（2026-12-14 ~ 2026-12-20）：`systemd`、`cron` 定时任务与 Bash 语法基础
- **接触内容**：
  - `systemd` 实战：`systemctl start/stop/restart/enable/daemon-reload`、编写 `.service` unit 文件托管后台脚本（配 `Restart=always` 自愈）
  - `journalctl` 高频排障（`-u`、`-f`、`--since`、`-p err`）
  - 定时任务与存储：`crontab -e` 语法 vs `systemd timer`、软链接 `ln -s` vs 硬链接、`df -i`（inode 概念）；（选做）Bandit 第 21–24 关 `cron` 专项
  - **后半周切入 Bash 语法**：变量与引号区别、数组、`[[ ... ]]` 条件测试、`for`/`while` 循环、函数与位置参数（`$1`、`$@`、`$?`）
- **本周目标**：
  - [ ] 把一个心跳脚本注册成 `systemd` 服务并模拟强杀后自动拉起
  - [ ] 配通一条 `cron` 定时任务，让 `scripts/health-check.sh` 定时把结果追加到日志文件并验证成功
  - [ ] 跑通 2 个带循环和参数的 Bash 小练习

#### W04（2026-12-21 ~ 2026-12-27）：Bash 工程化交付 + 开源项目摸底
- **接触内容**：
  - 生产脚本防坑：`set -euo pipefail`、`trap` 清理临时文件、ShellCheck 静态检查、`printf` 规范输出
  - **交付 3 个实用运维脚本到 `scripts/`**：
    1. 日志高频 IP / 状态码统计脚本（支持 `$1` 传参指定日志路径、参数校验）
    2. 升级版系统巡检告警脚本（封装函数、支持阈值传参、退出码规范）
    3. 指定目录旧日志自动打包归档（`tar -czf`）并清理超过 N 天的文件（`find -mtime +N`）
  - **【开源穿插 ①】开源社区摸底**：在 GitHub 挑选 1–2 个对新手友好的运维/Python/AI CLI 开源项目，阅读其 `README` 与 `CONTRIBUTING.md`，筛选带有 `good first issue` 标签的任务
- **本周目标**：
  - [ ] 3 个脚本全部通过 ShellCheck 无严重警告并有实际测试记录
  - [ ] 建好自己的开源备选清单（明确 1 个目标仓库和至少 1 个可下手的小 Issue）

---

### 第 2 个月：Git 协作流、Python 运维实战与首个开源 PR（2026.12 末 – 2027.01）

> 因已有 Python 基础语法底子，跳过教材式语法背诵，直接切入工程化模块与真实交付。

#### W05（2026-12-28 ~ 2027-01-03）：Git 协作流 + Python 工程环境与文本/配置处理
- **接触内容**：
  - **Git 进阶与开源工作流**：`branch`、`merge`、冲突解决、`stash`、`revert` vs `reset`、`git log --oneline --graph`、Fork + Branch + Pull Request 标准流程
  - **Python 工程化起步**：`python3 -m venv` / `uv` 隔离环境、`pip`、`requirements.txt`、`pathlib`、`with open` 大文件流式读取、正则 `re`、`json`/`csv`/`PyYAML`
  - **正则专项实战（1 天）**：高频元字符（`^ $`、`. * + ?`、`[] [^]`、`\d \w \s \S`、`{m,n}`）、`(...)` 捕获分组、贪婪 vs 非贪婪 `.*?`（直接用真实日志 + 配置文件出题演练）
- **本周目标**：
  - [ ] 本仓库能熟练走分支开发并合并回 `main`；在本地完成选定开源项目的 Fork 与环境跑通
  - [ ] 写出 2 个 Python 配置/文本处理小工具（如解析并校验 YAML/JSON 配置）

#### W06（2027-01-04 ~ 2027-01-10）：Python 日志分析 CLI + `subprocess` + 首个开源 PR
- **接触内容**：
  - 用 Python 结合 `argparse`、`re`、`collections.Counter` 开发标准 CLI 日志分析工具（支持输出终端报告与 JSON）
  - `subprocess.run` 调用系统命令（`df`/`ss`/`systemctl`）并捕获标准输出与退出码
  - **【开源穿插 ②】发出首个 PR**：向选定的开源项目提交人生第 1 个 PR（从修文档/翻译、补单测、修小脚本 Bug 或补提示信息入手）
- **本周目标**：
  - [ ] 交付 `scripts/log_analyzer.py` CLI 工具（带 `--help` 参数说明）
  - [ ] 完成至少 1 次开源仓库 Fork → 修改 → 提交 PR（记录 Review 互动过程）

#### W07（2027-01-11 ~ 2027-01-17）：Python 网络探活、日志、`pytest` 与告警推送
- **接触内容**：
  - `requests` 库（GET/POST、状态码、超时与重试）、`try/except` 精确异常处理
  - `logging` 模块（同时输出控制台与 `RotatingFileHandler` 轮转日志）、`python-dotenv` 隔离 Webhook 密钥
  - `pytest` 单元测试入门（mock 网络响应测试核心探活逻辑）
- **本周目标**：
  - [ ] 交付“HTTP 服务健康探活工具”：定时检测接口响应耗时，连续失败 3 次触发飞书/Discord/Slack Webhook 告警，且有 **5+ 个通过的 `pytest` 测试用例**

#### W08（2027-01-18 ~ 2027-01-24）：Python 工具集收口 + 网络排障提前启动
- **接触内容**：
  - 用 `ruff` 规范代码格式，为 1 月写的 Python 运维工具补齐 `README` 与月度复盘（对比 Bash vs Python 适用边界）
  - **提前开启网络排障基础**：TCP/IP 分层、子网掩码/端口、TCP 三次握手、`TIME_WAIT`/`CLOSE_WAIT`、`ping`、`dig`/`nslookup`、`curl -v`、`traceroute`/`mtr`
- **本周目标**：
  - [ ] Python 运维工具目录代码整洁、`ruff` 零报错、`pytest` 全绿
  - [ ] 画出“浏览器输入域名打不开页面”的 6 层标准排查流程图

---

### 第 3 个月：云服务器上云、Nginx/HTTPS、数据库与 Phase 1 考核（2027.01 末 – 2027.03 初）

#### W09（2027-01-25 ~ 2027-01-31）：云服务器安全加固 + `tcpdump` + Bandit 13–14
- **接触内容**：
  - 购入入门级 Linux 云服务器（Ubuntu 24.04），理解云安全组
  - 基础安全加固：非 root sudo 用户、SSH 公钥免密、禁用 root 与密码登录、`~/.ssh/config` 别名直连、`ufw` 防火墙、`fail2ban` 防爆破
  - 抓包入门：`sudo tcpdump -i any port 80 -nn` 观察包往返；**重启 Bandit 13–14**（`ssh -i` 私钥登录、`nc` 连本地端口）
- **本周目标**：
  - [ ] 本机仅靠 `ssh my-vps` 免密登录，验证 root/密码登录被拒，翻看 `/var/log/auth.log` 验证 `fail2ban` 生效
  - [ ] 通关 Bandit 13–14

#### W10（2027-02-01 ~ 2027-02-07）：Nginx 反向代理、HTTPS 全链路 + Bandit 15（春节周保持连续轻练）
- **接触内容**：
  - 在云服务器部署最简 FastAPI Hello 服务并用 `systemd` 托管
  - Nginx 核心：`server_name`、`location`、`proxy_pass`、转发头（`Host`/`X-Real-IP`/`X-Forwarded-For`）、`nginx -t`
  - 域名 DNS A 记录解析 + `certbot` 申请 Let's Encrypt 免费证书并验证自动续期（**约 Day 45 前购入域名后补做真实域名 + Certbot，Day 31 先用自签名证书跑通 Nginx HTTPS 443 全链路**）；**通关 Bandit 15**（`openssl s_client`）
- **本周目标**：
  - [ ] 通过 `https://你的域名` 正常访问后端，HTTP 自动 301 跳转 HTTPS

#### W11（2027-02-08 ~ 2027-02-14）：Nginx 故障注入盲排与复盘
- **接触内容**：
  - 故意制造 3 类经典线上故障并盲排恢复：502 Bad Gateway（后端挂掉或端口错）、403（目录权限或运行用户错）、连接超时（`ufw`/安全组误封）
- **本周目标**：
  - [ ] 在 `postmortems/` 目录产出 **3 篇标准故障复盘**（现象 → 排查证据 → 根因 → 修复 → 预防）

#### W12（2027-02-15 ~ 2027-02-21）：PostgreSQL 运维与备份恢复实战
- **接触内容**：
  - PostgreSQL 安装、目录、`postgresql.conf`/`pg_hba.conf`、`psql`、独立业务用户与最小权限、索引与 `EXPLAIN` 初探
  - `pg_dump` / `pg_restore` 逻辑备份 + 定时备份脚本 + **删表恢复演练**
- **本周目标**：
  - [ ] 验证未授权来源无法连库；完成一次“备份 → 故意删表 → 从备份完整还原”全流程测试

#### W13（2027-02-22 ~ 2027-02-28）：Redis 运维、`logrotate` 与系统极限排障
- **接触内容**：
  - Redis 基础：RDB vs AOF 持久化、`maxmemory` 淘汰策略、绑定内网监听与密码安全
  - 配置 `/etc/logrotate.d/` 实现应用日志按天切割压缩
  - 本地实验演练 3 种致命故障：磁盘写满（`lsof | grep deleted` 找已删未释放句柄）、inode 耗尽、内存吃紧触发 OOM（`dmesg`）
- **本周目标**：
  - [ ] 熟练联用 `du`、`df -ih`、`lsof`、`free`、`vmstat`/`iostat` 定位资源瓶颈

#### W14（2027-03-01 ~ 2027-03-07）：Phase 1 综合考核与速查手册收口
- **接触内容**：
  - 模拟考核：从零初始化一台虚拟机 → 安全加固 → 起 Python 服务 + Postgres + Redis + Nginx HTTPS + 自动备份 + logrotate
  - 整理 Phase 1 面试高频题（Linux 权限/进程/OOM/TCP 与 HTTPS 握手/502 与 504 区别）
- **本周目标**：
  - [ ] 输出《Linux 与网络排障速查手册》并提交 GitHub（**Phase 1 提前 3 周收官！**）

---

## Phase 2：容器化、主项目与工程自动化（W15 – W31）

### 第 4 个月：Docker 与 Docker Compose 精通（2027.03 – 2027.04 初）

#### W15（2027-03-08 ~ 2027-03-14）：Docker 核心机制与基础命令
- **接触内容**：Docker Engine 安装、镜像分层缓存、容器生命周期（`run/exec/logs/inspect/rm`）、端口映射、环境变量
- **本周目标**：
  - [ ] 熟练进入运行中容器排查进程、网络和日志

#### W16（2027-03-15 ~ 2027-03-21）：Dockerfile 最佳实践与镜像优化
- **接触内容**：`FROM/WORKDIR/COPY/RUN/CMD/ENTRYPOINT` 区别、`.dockerignore`、多阶段构建（Multi-stage）、镜像瘦身、非 root 用户运行容器
- **本周目标**：
  - [ ] 把 1 月的 Python 服务打包成多阶段镜像，体积缩小 40%+ 且以非 root 用户运行

#### W17（2027-03-22 ~ 2027-03-28）：Docker 存储卷、网络与 Compose 编排
- **接触内容**：Bind Mount vs Named Volume、Bridge/Custom Network DNS 互通、`compose.yaml`（`depends_on` + `healthcheck` + `.env` 分离）
- **本周目标**：
  - [ ] 一条 `docker compose up -d` 拉起 Web + Postgres + Redis + Nginx，验证删除并重建数据库容器后数据无损

#### W18（2027-03-29 ~ 2027-04-04）：容器实战巩固 + 旧课设工程化重构 + 【开源穿插 ③】
- **接触内容**：
  - 容器安全与资源限制（`mem_limit` / `cpus`）、排查容器启动失败/OOM
  - **旧项目救活实战**：拉取自己的 [`fingerprint-enhancement-gan`](https://github.com/secondzf/fingerprint-enhancement-gan) 课设，清理写死路径与环境依赖，补齐 `requirements.txt`、`Dockerfile`（CPU 推理模式）与一键复现 `README.md`
  - **【开源穿插 ③】**：寻找 1 个缺少或需要优化 `Dockerfile`/`compose.yaml` 的开源 AI/Python 小项目尝试提 PR
- **本周目标**：
  - [ ] 学会 `docker stats` 与 `docker events` 排障，向开源项目提交或筹备容器化相关 PR
  - [ ] 让 `fingerprint-enhancement-gan` 做到任何机器一条 `docker run` 即可稳定复现推理，彻底消灭环境/路径报错

---

### 第 5 个月：主项目落地——可控、可运维的 AI 服务（2027.04 – 2027.05 初）

> **定位原则**：AI 只是业务载体，核心展现**工程稳定性、安全隔离与资源控制**。

#### W19（2027-04-05 ~ 2027-04-11）：FastAPI 后端与 LLM API 异步集成
- **接触内容**：FastAPI 路由、Pydantic 校验、异步调用外部 LLM API（OpenAI 兼容）、API Key 安全注入与隔离
- **本周目标**：
  - [ ] 跑通基础问答接口（支持流式/JSON），无硬编码密钥

#### W20（2027-04-12 ~ 2027-04-18）：Postgres `pgvector` 向量检索（简易 RAG）
- **接触内容**：启用 `pgvector` 扩展、Markdown 文档切分与 Embedding API 入库、基于知识库的问答链路
- **本周目标**：
  - [ ] 能将自己的 `ops-journey` 笔记入库，通过接口问答自己的运维笔记，数据持久化在 Postgres

#### W21（2027-04-19 ~ 2027-04-25）：Redis 缓存、接口限流与防刷
- **接触内容**：Redis 缓存高频查询省 Token 降延迟、基于 IP/用户的限流中间件
- **本周目标**：
  - [ ] 重复查询毫秒级返回（命中缓存），超频请求稳定返回 `429 Too Many Requests`

#### W22（2027-04-26 ~ 2027-05-02）：生产级工程特性补齐
- **接触内容**：`/healthz`（检查 DB + Redis）与 `/readyz`、结构化 JSON 日志（含 `request_id`/耗时/Token 数）、LLM 超时与指数退避重试、优雅停机（SIGTERM）
- **本周目标**：
  - [ ] `docker stop` 时能等进行中请求处理完再退出，不直接断联报错

#### W23（2027-05-03 ~ 2027-05-09）：主项目线上部署与文档完善
- **接触内容**：整套 Compose 部署上云、Nginx 反代 + HTTPS + CORS + 请求体大小限制、编写 `README.md` 与 `.env.example`
- **本周目标**：
  - [ ] 任何人照着 `README.md` 5 分钟内一键复现整套 AI 服务

---

### 第 6 个月：CI/CD 自动化流水线与质量门禁（2027.05 – 2027.06 初）

#### W24（2027-05-10 ~ 2027-05-16）：GitHub Actions 入门与 CI 门禁
- **接触内容**：Workflow YAML、依赖缓存、自动运行 `ruff` 检查 + `pytest` 单元测试
- **本周目标**：
  - [ ] 每次 PR/push 自动拦截未通过 lint 或测试的代码

#### W25（2027-05-17 ~ 2027-05-23）：自动构建镜像并推 GHCR
- **接触内容**：Docker Buildx 缓存加速、镜像双标签策略（`latest` + Git commit SHA）、推送到 GHCR
- **本周目标**：
  - [ ] CI 通过后自动产出可拉取的带 commit SHA 镜像

#### W26（2027-05-24 ~ 2027-05-30）：CD 自动部署与 Secrets 管理
- **接触内容**：GitHub Secrets 管理私钥、Actions SSH 触发远端滚动更新（`compose pull && up -d`）并清理旧悬空镜像
- **本周目标**：
  - [ ] 改一行代码 `git push`，2–3 分钟内线上自动完成无感更新

#### W27（2027-05-31 ~ 2027-06-06）：冒烟测试、一键回滚 + 【开源穿插 ④】
- **接触内容**：部署后自动请求 `/healthz` 做 Smoke Test、失败触发一键回滚到上一版本 SHA；向开源项目尝试贡献 CI/文档测试相关 PR
- **本周目标**：
  - [ ] 演练“推错配置 → `/healthz` 拦截告警 → 一键回滚恢复”

---

### 第 7 个月：可观测性、AI 监控、压测与日语节点（2027.06 – 2027.07 初）

#### W28（2027-06-07 ~ 2027-06-13）：Prometheus 指标体系搭建
- **接触内容**：Pull 模式原理、部署 Prometheus + `node_exporter` + `cAdvisor`、FastAPI 暴露 `/metrics`（QPS、P95/P99、5xx）
- **本周目标**：
  - [ ] Prometheus UI 查到主机、容器与应用四黄金指标

#### W29（2027-06-14 ~ 2027-06-20）：Grafana 看板与 Alertmanager 告警
- **接触内容**：PromQL（`rate()`、`histogram_quantile()`）、搭建监控大盘并导出 JSON 备份；配置 Alertmanager 告警规则并推送飞书/Discord/Slack
- **本周目标**：
  - [ ] 手动停掉一个容器，1–2 分钟内收到告警通知，拉起后收到 Resolved 通知

#### W30（2027-06-21 ~ 2027-06-27）：AI 链路观测（Langfuse / OpenTelemetry）
- **接触内容**：接入 Langfuse 或 OTel Tracing，记录每次 LLM 调用 Prompt、耗时、Token 消耗与成本估算
- **本周目标**：
  - [ ] 面板上可清晰追踪单次请求链路、Token 成本分布与慢请求堆栈

#### W31（2027-06-28 ~ 2027-07-04）：全链路压测复盘 + 【认证节点：2027.07 JLPT】
- **接触内容**：用 `k6` 或 `locust` 对主项目做并发压测（Mock LLM 延迟以测出网关/DB/Redis 瓶颈），调优前后对比；兼顾 **2027 年 7 月 JLPT（N2/N1）考试**
- **本周目标**：
  - [ ] 输出《主项目压测与可观测性实战复盘》（含 Grafana 截图与对比数据）

---

## Phase 3：公有云、IaC、K8s 与进阶自动化（W32 – W50）

### 第 8 个月：AWS 核心与成本安全（2027.07 – 2027.08 初）

#### W32（2027-07-05 ~ 2027-07-11）：AWS 安全防线、预算熔断与 IAM
- **接触内容**：Root 启用 MFA、建管理员 IAM User、配置 **AWS Budgets 预算告警（\$5 阈值）**、IAM Role 与最小权限 Policy
- **本周目标**：
  - [ ] 封存 Root 账号，预算告警测试生效

#### W33（2027-07-12 ~ 2027-07-18）：VPC 网络架构实战
- **接触内容**：CIDR、VPC、公有/私有子网、IGW、Route Table、Security Group vs NACL
- **本周目标**：
  - [ ] 搭出“公有子网放跳板机/ALB，私有子网放数据库”的隔离 VPC

#### W34（2027-07-19 ~ 2027-07-25）：EC2、S3、RDS 上云部署
- **接触内容**：EC2 + 实例 Role（无硬编码 AK/SK）、S3 桶策略与生命周期、RDS PostgreSQL 私有部署、主项目跑通上云
- **本周目标**：
  - [ ] 应用通过内网连 RDS，备份存 S3

#### W35（2027-07-26 ~ 2027-08-01）：CloudWatch 与资源清零复盘
- **接触内容**：CloudWatch Logs、账单明细复核、彻底销毁计费资源（EC2/NAT/RDS/EIP）防反薅
- **本周目标**：
  - [ ] 账单接近零费用，输出 AWS 上云踩坑笔记

---

### 第 9 个月：Terraform 基础设施即代码（2027.08）

#### W36（2027-08-02 ~ 2027-08-08）：Terraform 核心工作流
- **接触内容**：HCL 语法、Provider/Resource/Variable/Output、`init/plan/apply/destroy`、State 机制
- **本周目标**：
  - [ ] 用 Terraform 创建第一个 S3/EC2 资源并干净销毁

#### W37（2027-08-09 ~ 2027-08-15）：Terraform 编排 VPC、安全组与 EC2
- **接触内容**：用代码定义完整 VPC、子网、路由表、安全组及 EC2（含 `user_data` 自动装 Docker）
- **本周目标**：
  - [ ] 一条 `terraform apply` 起完整容器宿主机

#### W38（2027-08-16 ~ 2027-08-22）：Terraform 编排 RDS、S3、IAM 与模块化
- **接触内容**：代码化 RDS + S3 + IAM Role、敏感变量注入（不入库 Git）、`modules/` 复用与 S3 Remote State
- **本周目标**：
  - [ ] 支持 dev/prod 参数切换，全套云资源代码化

#### W39（2027-08-23 ~ 2027-08-29）：销毁重建压力测试
- **接触内容**：从零创建 → 部署验证主项目 → `terraform destroy` 全量销毁并核对无孤儿资源
- **本周目标**：
  - [ ] 实现 10 分钟内“自动化建云环境 → 部署 → 销毁归零”

---

### 第 10–11 个月：Kubernetes 实战（2027.08 末 – 2027.10）

#### W40（2027-08-30 ~ 2027-09-05）：K8s 架构与本地集群（`kind` / `k3s`）
- **接触内容**：Control Plane 与 Node 组件职责；本地搭起 `kind` 或 `k3s`；Pod、Deployment、ReplicaSet
- **本周目标**：
  - [ ] 跑通本地集群，验证多副本 Pod 被删后自动自愈

#### W41（2027-09-06 ~ 2027-09-12）：Service 与 Ingress 流量入口
- **接触内容**：ClusterIP / NodePort / LoadBalancer、CoreDNS、部署 Nginx Ingress Controller
- **本周目标**：
  - [ ] 外部 HTTP 请求通过 Ingress 域名路由到集群内 Pod

#### W42（2027-09-13 ~ 2027-09-19）：ConfigMap、Secret 与 PVC 持久化
- **接触内容**：配置与密钥注入（印证 `base64` 非加密）、PV/PVC 存储卷声明
- **本周目标**：
  - [ ] 在 K8s 中跑通带 PVC 持久化的 Postgres 与 Redis

#### W43（2027-09-20 ~ 2027-09-26）：主项目完整迁移上 K8s
- **接触内容**：编写主项目全套 Manifests（Namespace、Deployment、Service、Ingress、ConfigMap、Secret、PVC）
- **本周目标**：
  - [ ] 整套 AI 服务在 K8s 集群内端到端跑通所有接口

#### W44（2027-09-27 ~ 2027-10-03）：健康探针与资源限制
- **接触内容**：`startupProbe`/`livenessProbe`/`readinessProbe`、`requests` vs `limits`（CPU 节流与 OOMKilled）
- **本周目标**：
  - [ ] 模拟慢启动和内存溢出，观察探针摘流与 `OOMKilled` 状态变化

#### W45（2027-10-04 ~ 2027-10-10）：HPA 自动扩缩容与滚动更新回滚
- **接触内容**：`metrics-server`、HPA 配置、`RollingUpdate` 策略、`kubectl rollout status/history/undo`
- **本周目标**：
  - [ ] 压测触发自动扩容；推坏镜像后 `rollout undo` 秒级回滚

#### W46（2027-10-11 ~ 2027-10-17）：K8s 五大高频故障盲排演练
- **接触内容**：刻意复现并排查 `ImagePullBackOff`、`CrashLoopBackOff`、`Pending`、Service 无 Endpoints、Pod 内 DNS 不通
- **本周目标**：
  - [ ] 形成 `describe/logs/exec/events` 四步排障手顺，写出 2 篇 K8s 排障复盘

#### W47（2027-10-18 ~ 2027-10-24）：Helm 与 Kustomize 多环境管理
- **接触内容**：Kustomize `base/overlays` 区分开发/生产配置，了解 Helm Chart 并尝试用 Helm 部署集群组件
- **本周目标**：
  - [ ] 能用一条命令切换部署 dev/prod 不同配置

---

### 第 11 个月下：进阶运维三件套提前点亮（2027.10 末 – 2027.11 中）

#### W48（2027-10-25 ~ 2027-10-31）：Ansible 批量配置管理
- **接触内容**：Inventory、Ad-hoc 命令、Playbook、Roles，实现一次初始化多台 Linux 服务器（装 Docker/安全加固）
- **本周目标**：
  - [ ] 用一个 Ansible Playbook 对新虚拟机实现“一键初始化+装 Docker+配防火墙”

#### W49（2027-11-01 ~ 2027-11-07）：镜像与供应链安全（`Trivy`）
- **接触内容**：`trivy image` 扫描容器高危漏洞、Python 依赖漏洞检查，接入 GitHub Actions 作为安全门禁
- **本周目标**：
  - [ ] 流水线可拦截含高危 CVE 漏洞的基础镜像并给出升级修复记录

#### W50（2027-11-08 ~ 2027-11-14）：GitOps 实践（ArgoCD）
- **接触内容**：在本地 K8s 集群安装 ArgoCD，把 W43 的 K8s 部署升级为 Git 仓库驱动自动同步
- **本周目标**：
  - [ ] 修改 Git 中的副本数并 `git push`，ArgoCD 自动检测到漂移并完成集群同步

---

## Phase 4：作品集收口、认证、开源与求职毕业（W51 – W122）

### 2027.11 中 – 2027.12：作品集、简历与语言/云认证节点（W51 – W57）
- **W51（2027-11-15 ~ 2027-11-21）**：绘制全链路架构图与 CI/CD/GitOps 流程图，整理 GitHub 主页与项目目录
- **W52（2027-11-22 ~ 2027-11-28）**：精修 5 篇最有含金量的故障复盘博客（Linux、Nginx/HTTPS、Docker/CI、Prometheus、K8s/Terraform）
- **W53（2027-11-29 ~ 2027-12-05）**：拉取 20 份目标岗位 JD（日本 29 卒インフラ/SRE + 国内校招/实习），产出中/日/英简历初稿（含开源 PR 经历）
- **W54（2027-12-06 ~ 2027-12-12）**：**【认证节点】2027.12 JLPT N1（及可选 TOEIC）冲刺与应试**
- **W55–W56（2027-12-13 ~ 2027-12-26）**：AWS SAA 摸底测试，定位高可用/多 AZ/安全合规盲区
- **W57（2027-12-27 ~ 2028-01-02）**：定下 2028 上半年求职目标企业清单与投递时间表

### 2028.01 – 2028.02：拿下 AWS SAA + 技术面试题库冲刺（W58 – W65）
- **W58–W60（2028-01-03 ~ 2028-01-23）**：AWS SAA 考点刷题冲刺（模拟卷稳定 80%+）
- **W61（2028-01-24 ~ 2028-01-30）**：春节轻量期——模拟卷复盘与简历细节打磨，保持每天 30–60 分钟手感
- **W62–W63（2028-01-31 ~ 2028-02-13）**：**【认证节点】参加 AWS SAA 考试拿证**；整理中/英/日核心技术面试问答库
- **W64–W65（2028-02-14 ~ 2028-02-27）**：完成 2–3 次模拟技术面（练熟用 3 分钟讲清主项目架构、压测调优、3 个故障复盘与开源贡献）

### 2028.03 – 2028.06：黄金投递期（日本 29 卒本选考 / 国内暑期实习）+ OSPP（W66 – W82）
- **W66–W70（2028-02-28 ~ 2028-04-02）**：
  - 日本 29 卒正式投递（ES/简历/SPI 或技术笔试）& 国内暑期运维/SRE 实习投递
  - **【开源穿插 ⑤】** 关注并申报 **OSPP（开源之夏）/ GSoC** 课题（优先云原生/K8s/AI 工具链方向）
- **W71–W78（2028-04-03 ~ 2028-05-28）**：高频面试复盘期（每次面试后当天补齐真题盲区）+ 推进开源项目或暑期实习准备
- **W79–W82（2028-05-29 ~ 2028-06-25）**：争取拿到暑期实习 Offer 或日本 29 卒首批内定

### 2028.07 – 2028.11：国内秋招 / 真实工程深化 / 毕业设计启动（W83 – W104）
- **W83–W91（2028-06-26 ~ 2028-08-27）**：国内秋招提前批 / 实习转正答辩 / OSPP 项目结项冲刺；或进行**多环境灾备与高可用演练**（跨区故障切换、蓝绿/金丝雀发布、CDN + WAF）
- **W92–W104（2028-08-28 ~ 2028-11-26）**：秋招正式批收尾定 Offer，同步推进毕业设计开题与核心实验压测数据收集

### 2028.12 – 2029.03：语言打磨、毕设收尾与入职衔接（W105 – W122）
- **W105–W109（2028-11-27 ~ 2028-12-31）**：整理全部技术输出成个人知识库；强化 IT 日语敬语、障害報告（故障汇报）与周会口语
- **W110–W114（2029-01-01 ~ 2029-02-04）**：完成毕业论文撰写与答辩；预习目标公司技术栈
- **W115–W122（2029-02-05 ~ 2029-04-01）**：办理毕业与学位证/在留/入职手续，顺利入职！

---

## 本周（W02：12-07 ~ 12-13）接下来的具体日程

- [x] **Day 08（12-08）**：`tr`、`tar`/`gzip`、`cp`/`mkdir -p`、剥离 `[PID]` 统计 `syslog` Top 10、Bandit 11–12
- [ ] **Day 09（12-09）**：**重定向专题（`0/1/2`、`>` vs `>>`、`2>`、`2>&1`、`&>`、`tee`）** + `grep -rn` 全目录检索（顺便补齐 `record/day08.md`）
- [ ] **Day 10（12-10）**：**模拟 Nginx 访问日志实战**（Top IP、4xx/5xx 比例、`awk` 流量求和/均值、`sed -i.bak` 精准改配置）
- [ ] **Day 11（12-11）**：W02 文本三剑客 + 重定向小测验（自己手写一条完整日志清洗统计指令）
- [ ] **Day 12–13（12-12 ~ 12-13 周末）**：**提前开启 W03**——`systemd` 与 `journalctl` 服务日志排障入门
