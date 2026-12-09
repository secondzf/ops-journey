# day09

## 1. 输入输出重定向专题（`0` / `1` / `2`、`>`、`2>`、`&>`、`tee`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ mkdir -p /tmp/day09review && cd /tmp/day09review
second@DESKTOP-I6EEPPQ:/tmp/day09review$ ls -d ~/ops-journey /no_such_dir
ls: cannot access '/no_such_dir': No such file or directory
/home/second/ops-journey

second@DESKTOP-I6EEPPQ:/tmp/day09review$ ls -d ~/ops-journey /no_such_dir > ok.log 2> err.log
second@DESKTOP-I6EEPPQ:/tmp/day09review$ cat ok.log err.log
/home/second/ops-journey
ls: cannot access '/no_such_dir': No such file or directory

second@DESKTOP-I6EEPPQ:/tmp/day09review$ ls -d ~/ops-journey /no_such_dir &> all.log
second@DESKTOP-I6EEPPQ:/tmp/day09review$ cat all.log
ls: cannot access '/no_such_dir': No such file or directory
/home/second/ops-journey

second@DESKTOP-I6EEPPQ:/tmp/day09review$ ~/ops-journey/scripts/health-check.sh | tee -a health.log
=== System Health Report (2026-12-09 20:11:13) ===
Uptime: up 1 hour, 43 minutes
Available Memory: 6101 MB
Disk Usage (/): 1%
[OK] System health is good.
```

- 三条默认通道：标准输入（`0`，键盘等）、标准输出（`1`，正常输出）、标准错误（`2`，报错输出）
- `>` 覆盖写入、`>>` 追加写入（默认只重定向 `1` 号标准输出）
- `2>` 单独重定向标准错误；`&>`（或 `> 文件 2>&1`）将标准输出与标准错误合并到同一文件
- `tee`：在屏幕正常打印的同时保存到文件（`-a` 为追加写入）

## 2. 全目录递归检索（`grep -rn`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ grep -irn --exclude-dir=.git "bandit" ~/ops-journey/ | head -n 3
/home/second/ops-journey/record/day08.md:95:## 附录——Bandit 记录（Level 11–12）
/home/second/ops-journey/record/day06.md:87:## 附录——Bandit 记录（Level 9–10）
/home/second/ops-journey/record/day06.md:91:  bandit9@bandit:~$ strings -n 8 data.txt | head -n 10

second@DESKTOP-I6EEPPQ:~/ops-journey$ grep -rn "awk" ~/ops-journey/scripts/ | head -n 3
/home/second/ops-journey/scripts/health-check.sh:2:avail_mb=$(free -m | awk '/^Mem:/ {print $7}')
/home/second/ops-journey/scripts/health-check.sh:3:disk_pct=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
```

- `-r`：从指定目录开始递归遍历整棵文件目录树（与 `rm -r`、`cp -r` 同理）；`-n` 显示行号；`-i` 忽略大小写；`--exclude-dir=.git` 跳过 `.git` 杂音

## 3. 模拟 Nginx 访问日志实战（`awk` 过滤与汇总）

```bash
# 注：此处仅用 10 行模拟数据演示结构，真实大日志不会直接 cat 整份文件
second@DESKTOP-I6EEPPQ:/tmp$ cat access.log
192.168.1.10 - - [09/Dec/2026:10:01:01 +0800] "GET /index.html HTTP/1.1" 200 1024
10.0.0.5 - - [09/Dec/2026:10:01:05 +0800] "POST /api/chat HTTP/1.1" 200 4096
192.168.1.10 - - [09/Dec/2026:10:01:12 +0800] "GET /favicon.ico HTTP/1.1" 404 512
203.0.113.8 - - [09/Dec/2026:10:01:20 +0800] "GET /admin HTTP/1.1" 403 256
192.168.1.10 - - [09/Dec/2026:10:01:25 +0800] "GET /style.css HTTP/1.1" 200 2048
203.0.113.8 - - [09/Dec/2026:10:01:30 +0800] "GET /.env HTTP/1.1" 404 512
10.0.0.5 - - [09/Dec/2026:10:02:01 +0800] "POST /api/chat HTTP/1.1" 500 128
203.0.113.8 - - [09/Dec/2026:10:02:10 +0800] "GET /wp-login.php HTTP/1.1" 404 512
10.0.0.8 - - [09/Dec/2026:10:02:15 +0800] "GET /healthz HTTP/1.1" 200 64
10.0.0.5 - - [09/Dec/2026:10:02:20 +0800] "POST /api/chat HTTP/1.1" 502 256
```

```bash
# Top 3 访问 IP
second@DESKTOP-I6EEPPQ:/tmp$ awk '{print $1}' access.log | sort | uniq -c | sort -nr | head -n 3
      3 203.0.113.8
      3 192.168.1.10
      3 10.0.0.5

# 状态码分布
second@DESKTOP-I6EEPPQ:/tmp$ awk '{print $9}' access.log | sort | uniq -c | sort -nr
      4 200
      3 404
      1 502
      1 500
      1 403

# 筛选状态码 >= 400 的报错请求
second@DESKTOP-I6EEPPQ:/tmp$ awk '$9 >= 400 {print}' access.log
203.0.113.8 - - [09/Dec/2026:10:01:20 +0800] "GET /admin HTTP/1.1" 403 256
203.0.113.8 - - [09/Dec/2026:10:01:30 +0800] "GET /.env HTTP/1.1" 404 512
203.0.113.8 - - [09/Dec/2026:10:02:10 +0800] "GET /wp-login.php HTTP/1.1" 404 512
192.168.1.10 - - [09/Dec/2026:10:01:12 +0800] "GET /favicon.ico HTTP/1.1" 404 512
10.0.0.5 - - [09/Dec/2026:10:02:20 +0800] "POST /api/chat HTTP/1.1" 502 256
10.0.0.5 - - [09/Dec/2026:10:02:01 +0800] "POST /api/chat HTTP/1.1" 500 128

# 统计总流量与平均响应字节数
second@DESKTOP-I6EEPPQ:/tmp$ awk '{ sum += $10 } END { print sum, sum/NR }' access.log
9408 940.8
```

- `awk` 三段式结构：`BEGIN { 读前初始化 } 条件 { 逐行动作 } END { 全部读完后汇总 }`；`NR` 在 `END` 块中代表总行数
- **安全异常分析**：`203.0.113.8` 短时间内高频访问 `/admin`（403）、`/.env`（404）、`/wp-login.php`（404）等敏感路径且无任何正常资源请求，属典型公网自动化扫描器特征

## 今日勘误与纠错

1. **`2&1> all.log` 语法写反导致拆成两条命令**：
   - 误写成 `2&1> all.log` 时，Bash 将 `2` 后紧跟的孤立 `&` 识别为后台运行，导致把 `2` 当成 `ls` 的第 3 个文件名参数（报错 `cannot access '2'`），同时后台起了一个作业。
   - 正确写法：`> all.log 2>&1`（`>` 在 `&` 前，且写在 `> all.log` 之后）或直接使用 Bash 简写 `&> all.log`。
2. **`grep -v " 200 "` 筛选报错请求的边界漏洞**：
   - 初次做题时写了 `grep -v " 200 " access.log`，虽在本例数据中恰好命中，但生产环境还有 `301`/`302`/`304` 等正常跳转与缓存状态码，直接排除 `200` 会误伤。
   - 严谨写法：使用 `awk '$9 >= 400'`（或 `awk '$(NF-1) >= 400'`）按数值判断。
3. **长格式日志选列调试记录**：
   - 初次面对未知日志结构时，先用 `head -n 1` 查看单行结构再测试列号；也可直接用 `$NF`（最后一列）、`$(NF-1)`（倒数第二列），或用 `awk -F'"'` 按引号切分避免逐列硬数。
