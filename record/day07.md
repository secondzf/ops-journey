# day07

> 本日内容：W01 七天总复习（不看笔记盲敲实战测验）

## 1. 系统与端口排查

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey/record$ ss -tunlp
Netid  State   Recv-Q  Send-Q      Local Address:Port      Peer Address:Port  Process
udp    UNCONN  0       0              127.0.0.54:53             0.0.0.0:*
udp    UNCONN  0       0           127.0.0.53%lo:53             0.0.0.0:*
udp    UNCONN  0       0          10.255.255.254:53             0.0.0.0:*
udp    UNCONN  0       0               127.0.0.1:323            0.0.0.0:*
udp    UNCONN  0       0                   [::1]:323               [::]:*
tcp    LISTEN  0       4096            127.0.0.1:45349          0.0.0.0:*      users:(("agy",pid=570,fd=14))
tcp    LISTEN  0       4096            127.0.0.1:45397          0.0.0.0:*      users:(("agy",pid=570,fd=12))
tcp    LISTEN  0       511             127.0.0.1:45979          0.0.0.0:*      users:(("MainThread",pid=450,fd=36))
tcp    LISTEN  0       1000       10.255.255.254:53             0.0.0.0:*
tcp    LISTEN  0       511             127.0.0.1:44827          0.0.0.0:*      users:(("MainThread",pid=390,fd=22))
tcp    LISTEN  0       511             127.0.0.1:28321          0.0.0.0:*      users:(("MainThread",pid=450,fd=31))
tcp    LISTEN  0       4096           127.0.0.54:53             0.0.0.0:*
tcp    LISTEN  0       4096        127.0.0.53%lo:53             0.0.0.0:*
```

```bash
               total        used        free      shared  buff/cache   available
Mem:           7.6Gi       1.5Gi       5.8Gi       4.2Mi       439Mi       6.1Gi
Swap:          2.0Gi          0B       2.0Gi
```

- 排查内存是否吃紧看 **`available`** 列（包含 `free` 和可随时回收的缓存）

## 2. 文件查找与元数据查看

- 第一次尝试时路径顺序写错且忘记屏蔽无权限报错（先用 `find --help` 调试修正了顺序）：

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey/record$ find /var/log -mtime -1 -size +100k -type f | head -n 10
find: ‘/var/log/private’: Permission denied
/var/log/syslog
/var/log/kern.log
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@00066200e4455fda-5c0e4a331b21d375.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@000662083c93b0fd-14ee126d25b92b68.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@4243f7f874b942729132cd291e27830d-0000000000006299-000662083cd00b3a.journal
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@000662083cd00e91-90c9c30364afae18.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@00066200e48817c2-2d0549e679a77010.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system.journal
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000.journal
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@4243f7f874b942729132cd291e27830d-000000000000603a-000662083c932abb.journal

second@DESKTOP-I6EEPPQ:~/ops-journey/record$ find /var/log -mtime -1 -size +100k -type f | grep -v 'Permission denied'
find: ‘/var/log/private’: Permission denied
/var/log/syslog
/var/log/kern.log
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@00066200e4455fda-5c0e4a331b21d375.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@000662083c93b0fd-14ee126d25b92b68.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@4243f7f874b942729132cd291e27830d-0000000000006299-000662083cd00b3a.journal
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@000662083cd00e91-90c9c30364afae18.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@00066200e48817c2-2d0549e679a77010.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system.journal
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000.journal
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@4243f7f874b942729132cd291e27830d-000000000000603a-000662083c932abb.journal
```

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey/record$ stat ~/ops-journey/README.md
  File: /home/second/ops-journey/README.md
  Size: 1003            Blocks: 8          IO Block: 4096   regular file
Device: 8,48    Inode: 54227       Links: 1
Access: (0644/-rw-r--r--)  Uid: ( 1000/  second)   Gid: ( 1000/  second)
Access: 2026-12-06 22:20:14.651579836 +0800
Modify: 2026-12-06 22:20:14.631702341 +0800
Change: 2026-12-06 22:20:14.631702341 +0800
 Birth: 2026-11-30 19:24:57.724841053 +0800
```

## 3. 用户筛选与数字权限实战

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey/record$ awk -F':' '$NF == "/bin/bash" {print$1,$NF}' /etc/passwd
root /bin/bash
second /bin/bash
```

*(调试记录：第一次写忘记加 `-F':'` 导致没有输出，随后补上通过。)*

- 题目作答：`644` 权限没有任何用户的 `x`（执行）权限，直接 `./脚本` 运行会报 **`Permission denied`**；改成 `755` 后可执行。验证过程如下：

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey/scripts$ touch day07test.sh
second@DESKTOP-I6EEPPQ:~/ops-journey$ echo "echo 'hello world'">scripts/day07test.sh
second@DESKTOP-I6EEPPQ:~/ops-journey/scripts$ cat day07test.sh
echo 'hello world'
second@DESKTOP-I6EEPPQ:~/ops-journey/scripts$ stat day07test.sh
  File: day07test.sh
  Size: 19              Blocks: 8          IO Block: 4096   regular file
Device: 8,48    Inode: 12919       Links: 1
Access: (0644/-rw-r--r--)  Uid: ( 1000/  second)   Gid: ( 1000/  second)
Access: 2026-12-07 18:20:41.630708386 +0800
Modify: 2026-12-07 18:20:41.542708362 +0800
Change: 2026-12-07 18:20:41.542708362 +0800
 Birth: 2026-12-07 18:19:43.838685290 +0800

second@DESKTOP-I6EEPPQ:~/ops-journey/scripts$ ./day07test.sh
bash: ./day07test.sh: Permission denied

second@DESKTOP-I6EEPPQ:~/ops-journey/scripts$ chmod 755 day07test.sh
second@DESKTOP-I6EEPPQ:~/ops-journey/scripts$ stat day07test.sh
  File: day07test.sh
  Size: 19              Blocks: 8          IO Block: 4096   regular file
Device: 8,48    Inode: 12919       Links: 1
Access: (0755/-rwxr-xr-x)  Uid: ( 1000/  second)   Gid: ( 1000/  second)
Access: 2026-12-07 18:20:41.630708386 +0800
Modify: 2026-12-07 18:20:41.542708362 +0800
Change: 2026-12-07 18:24:20.203257928 +0800
 Birth: 2026-12-07 18:19:43.838685290 +0800
```

## 4. 进程查找与信号终止

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey/scripts$ sleep 300 &
[1] 7764
second@DESKTOP-I6EEPPQ:~/ops-journey/scripts$ pgrep -af sleep
7764 sleep 300
```

- `pkill` / `kill` 默认向进程发送 **`-15`（`SIGTERM`）** 信号请求其正常退出；处于 `Stopped`（被 `Ctrl+Z` 冻结）状态的进程暂时无法响应 `-15`，需用 **`kill -9`（`SIGKILL`）** 由内核直接强杀终止

## 5. 日志统计组合拳

- 调试过程：先直接用了 `cat /var/log/syslog | sort | uniq -c ...`，发现每行都带精确时间戳导致统计次数全为 `1`，随后改用 `awk` 提取第 3 列统计：

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ cat /var/log/syslog | sort | uniq -c | sort -nr | head -n 5
      1 2026-12-07T18:29:57.803221+08:00 DESKTOP-I6EEPPQ wsl-pro-service[9086]: ...
      1 2026-12-07T18:29:54.223201+08:00 DESKTOP-I6EEPPQ systemd-resolved[109]: Clock change detected. Flushing caches.
...

second@DESKTOP-I6EEPPQ:~/ops-journey$ awk '{print $3}' /var/log/syslog | sort | uniq -c | sort -nr | head -n 5
   1336 kernel:
    535 systemd[1]:
     66 systemd-resolved[109]:
     53 systemd-timesyncd[110]:
     23 systemd[359]:
```

## 6. 配置文件过滤

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ sed '/^#/d;/^$/d' /etc/login.defs | head -n 10
MAIL_DIR        /var/mail
FAILLOG_ENAB            yes
LOG_UNKFAIL_ENAB        no
LOG_OK_LOGINS           no
SYSLOG_SU_ENAB          yes
SYSLOG_SG_ENAB          yes
FTMP_FILE       /var/log/btmp
SU_NAME         su
HUSHLOGIN_FILE  .hushlogin
ENV_SUPATH      PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
```

## 7 check脚本更新

见scripts

```dash
second@DESKTOP-I6EEPPQ:~/ops-journey/scripts$ ./health-check.sh
=== System Health Report (2026-12-07 19:14:49) ===
Uptime: up 1 hour, 13 minutes
Available Memory: 5549 MB
Disk Usage (/): 1%
[OK] System health is good.
```

## 今日勘误与纠错

1. **为什么 `find ... | grep -v 'Permission denied'` 去不掉报错？**
   - 原因：管道 **`|`** 只传输 **1 号通道（`stdout` 标准输出）**，不会传输 **2 号通道（`stderr` 标准错误）**。`Permission denied` 走的是 2 号通道，直接绕过 `grep` 输出到了屏幕上。
   - 正确写法：在 `find` 后直接把 2 号通道扔进黑洞 **`2>/dev/null`**（`find /var/log -mtime -1 -size +100k -type f 2>/dev/null`）。
2. **`find` 路径与参数顺序**：
   - 第一次误写为 `find -mtime -1 ... /var/log/syslog`；`find` 规范格式是 **`find <搜索目录> <条件>`**（要搜整个日志目录应写 `/var/log`，而不是具体文件 `/var/log/syslog`）。
3. **第 5 题拓展（去掉 `[PID]` 合并同服务）**：
   - 只需在 `awk` 后接 `| sed 's/\[[0-9]*\]//'` 即可把进程号去掉再统计（该正则属于拓展了解内容，后续 W04 再熟练运用）。
   - 正则拆解：`\[` 与 `\]` 为转义后的普通方括号，`[0-9]` 匹配单个数字，`*` 在**正则中**表示“前面的字符重复 0 次或多次”（区别于文件名通配符 `*` 代表任意内容；正则里任意内容是 `.*`）。因此 `\[[0-9]*\]` 精确匹配 `[109]`、`[21738]` 等纯数字进程号。

## 附录——升级 `scripts/health-check.sh`（阈值告警）

在 Day 02 基础巡检脚本上结合 `free -m`、`awk`、`sed` 与 Bash 条件判断，增加了内存与磁盘阈值告警及规范退出码（正常 `0`，告警 `1`）：

```bash
#!/bin/bash
avail_mb=$(free -m | awk '/^Mem:/ {print $7}')
disk_pct=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
status=0

echo "=== System Health Report ($(date '+%Y-%m-%d %H:%M:%S')) ==="
echo "Uptime: $(uptime -p)"
echo "Available Memory: ${avail_mb} MB"
echo "Disk Usage (/): ${disk_pct}%"

if [ "$avail_mb" -lt 1024 ]; then
    echo "[WARN] Available memory is below 1024 MB."
    status=1
fi

if [ "$disk_pct" -gt 80 ]; then
    echo "[WARN] Disk usage is above 80%."
    status=1
fi

if [ "$status" -eq 0 ]; then
    echo "[OK] System health is good."
fi

exit "$status"
```

- 验证方式：临时将磁盘阈值设为 `0` 运行脚本，确认输出 `[WARN] Disk usage is above 80%.` 且 `echo $?` 返回 `1`，随后恢复阈值为 `80`。
