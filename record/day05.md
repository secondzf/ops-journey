# day05

## 1. 前后台作业管理（`jobs` / `fg` / `bg`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ sleep 200
^Z
[1]+  Stopped                 sleep 200
second@DESKTOP-I6EEPPQ:~/ops-journey$ jobs
[1]+  Stopped                 sleep 200
second@DESKTOP-I6EEPPQ:~/ops-journey$ bg %1
[1]+ sleep 200 &
second@DESKTOP-I6EEPPQ:~/ops-journey$ jobs
[1]+  Running                 sleep 200 &
second@DESKTOP-I6EEPPQ:~/ops-journey$ fg %1
sleep 200
^C
```

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ sleep 200 &
[1] 28880
second@DESKTOP-I6EEPPQ:~/ops-journey$ bg 28880
bash: bg: 28880: no such job
```

- `Ctrl+Z`：将当前前台任务暂停并挂起到后台（状态为 `Stopped`）
- `命令 &`：直接让命令在后台运行
- `jobs`：查看当前终端的后台作业列表
- `bg %1`：让 1 号作业在后台继续运行（状态变为 `Running`）；`fg %1`：将 1 号作业拉回前台
- `%1` 是**作业号（Job ID）**，用于和系统进程号（PID）区分：`bg`/`fg` 只接受作业号，不接受 PID（`bg 1` 与 `bg %1` 效果相同，但统一加 `%` 是好习惯，因为 `kill` 同时接受 PID 和 `%作业号`，防止误杀系统进程）

## 2. 守护运行与按名查杀（`nohup` / `pgrep` / `pkill`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ nohup sleep 300 > /tmp/nohupreview.log 2>&1 &
[1] 30024
second@DESKTOP-I6EEPPQ:~/ops-journey$ pgrep -af sleep
30024 sleep 300
second@DESKTOP-I6EEPPQ:~/ops-journey$ pkill sleep
[1]+  Terminated              nohup sleep 300 > /tmp/nohupreview.log 2>&1
second@DESKTOP-I6EEPPQ:~/ops-journey$ pgrep sleep
second@DESKTOP-I6EEPPQ:~/ops-journey$
```

- `nohup ... &`：屏蔽终端关闭时的挂断信号，使后台程序不会因关闭终端而退出
- `> /tmp/nohupreview.log 2>&1`：将正常输出重定向到该日志文件，并将错误输出（`2`）合并到同一文件
- `pgrep` / `pkill`：按进程名直接搜索 / 终止进程（`-a` 显示完整命令行，`-f` 按完整命令行匹配）

## 3. 信号机制对比（`kill -15` vs `kill -9`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ sleep 300 &
[1] 32820
second@DESKTOP-I6EEPPQ:~/ops-journey$ sleep 200
^Z
[2]+  Stopped                 sleep 200
second@DESKTOP-I6EEPPQ:~/ops-journey$ pgrep -af sleep
32820 sleep 300
32849 sleep 200
second@DESKTOP-I6EEPPQ:~/ops-journey$ pkill sleep
[1]-  Terminated              sleep 300
second@DESKTOP-I6EEPPQ:~/ops-journey$ pgrep sleep
32849
second@DESKTOP-I6EEPPQ:~/ops-journey$ kill 32849
second@DESKTOP-I6EEPPQ:~/ops-journey$ kill -9 32849
[2]+  Killed                  sleep 200
```

- `kill` 和 `pkill` 默认发送 **`-15`（`SIGTERM`）** 信号，请求进程正常收尾并退出
- 被 `Ctrl+Z` 挂起（`Stopped`）的进程处于冻结状态，暂时无法响应 `-15`；使用 **`kill -9`（`SIGKILL`）** 由内核直接强杀，可立即终止

## 4. 文本处理与日志统计（`wc` / `cut` / `sort` / `uniq` / `grep` 进阶）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ wc -l /var/log/syslog
16165 /var/log/syslog
second@DESKTOP-I6EEPPQ:~/ops-journey$ grep -iE "warning|error" /var/log/syslog | wc -l
676
```

- `wc -l`：统计行数
- `grep` 常用组合参数：`-i` 忽略大小写，`-E` 启用扩展正则（支持 `|` 表示“或”）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ cut -d":" -f1,7 /etc/passwd | head -n 10
root:/bin/bash
daemon:/usr/sbin/nologin
bin:/usr/sbin/nologin
sys:/usr/sbin/nologin
sync:/bin/sync
games:/usr/sbin/nologin
man:/usr/sbin/nologin
lp:/usr/sbin/nologin
mail:/usr/sbin/nologin
news:/usr/sbin/nologin

second@DESKTOP-I6EEPPQ:~/ops-journey$ cut -d":" -f7 /etc/passwd | sort | uniq -c | sort -nr
     24 /usr/sbin/nologin
      2 /bin/bash
      1 /bin/sync
      1 /bin/false
```

- `cut -d":" -f1,7`：以 `:` 为分隔符，切出第 1 列与第 7 列
- `sort | uniq -c | sort -nr`：
  - `sort`：排序（`uniq` 只能合并相邻重复行，通常必须先 `sort`）
  - `uniq` 常用模式：不加参数合并相邻重复；`-c` 统计出现次数；`-u`（`unique`）只输出出现过 1 次的行；`-d`（`duplicated`）只输出重复出现过的行
  - `sort -nr`：按数字大小（`-n`）逆序（`-r`）排列

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ grep -in "systemd" /var/log/syslog | grep -v "timesyncd" | head -n 10
27:2026-11-30T12:47:22.917789+08:00 DESKTOP-I6EEPPQ systemd[1]: Mounted sys-fs-fuse-connections.mount - FUSE Control File System.
35:2026-11-30T12:47:22.918408+08:00 DESKTOP-I6EEPPQ systemd[1]: Mounted sys-kernel-config.mount - Kernel Configuration File System.
36:2026-11-30T12:47:22.918483+08:00 DESKTOP-I6EEPPQ systemd[1]: Finished keyboard-setup.service - Set the console keyboard layout.
37:2026-11-30T12:47:22.918494+08:00 DESKTOP-I6EEPPQ systemd-sysctl[75]: Couldn't write '1' to 'kernel/apparmor_restrict_unprivileged_userns', ignoring: No such file or directory
38:2026-11-30T12:47:22.918502+08:00 DESKTOP-I6EEPPQ systemd[1]: Starting systemd-journal-flush.service - Flush Journal to Persistent Storage...
39:2026-11-30T12:47:22.918507+08:00 DESKTOP-I6EEPPQ systemd[1]: Finished systemd-sysctl.service - Apply Kernel Variables.
40:2026-11-30T12:47:22.918511+08:00 DESKTOP-I6EEPPQ systemd[1]: Finished systemd-tmpfiles-setup-dev-early.service - Create Static Device Nodes in /dev gracefully.
41:2026-11-30T12:47:22.918515+08:00 DESKTOP-I6EEPPQ systemd[1]: Starting systemd-sysusers.service - Create System Users...
42:2026-11-30T12:47:22.918527+08:00 DESKTOP-I6EEPPQ systemd[1]: Finished systemd-sysusers.service - Create System Users.
43:2026-11-30T12:47:22.918532+08:00 DESKTOP-I6EEPPQ systemd[1]: Starting systemd-tmpfiles-setup-dev.service - Create Static Device Nodes in /dev...

second@DESKTOP-I6EEPPQ:~/ops-journey$ grep -iEc "error|warning|fail" /var/log/syslog
861
```

- `grep -n`：输出行号；`grep -v`：在输出中**反向排除**包含指定字符串的行（不会修改原文件）
- `grep -c`：只输出匹配到的总行数（等效于 `| wc -l`）

## 附录——Bandit 记录（Level 8）

- **Level 8 → 9**：找出只出现一次的行，可用 `sort data.txt | uniq -c | sort -n` 找计数为 1 的行，或直接用 `sort data.txt | uniq -u`
