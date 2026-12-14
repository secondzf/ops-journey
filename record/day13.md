# day13

> 本日内容：W02 + W03 命令盲敲总复习（7 关）

## 1. `tr`、`cp -t` 与 `tar` 打包解压

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ echo "cpu=75%       mem=40%" | tr -d "%" | tr -s ' '
cpu=75 mem=40

second@DESKTOP-I6EEPPQ:/tmp/rev13$ cp -t . ~/ops-journey/record/day01.md ~/ops-journey/record/day02.md && ls -la
total 28
drwxr-xr-x  2 second second 4096 Dec 13 19:45 .
drwxrwxrwt 10 root   root   4096 Dec 13 19:44 ..
-rw-r--r--  1 second second 9743 Dec 13 19:45 day01.md
-rw-r--r--  1 second second 7086 Dec 13 19:45 day02.md

# 调试记录：首次把 day01.md 误放在 -f 后第一位，导致 day01.md 副本被压缩包覆盖（9743 -> 3499 字节）
second@DESKTOP-I6EEPPQ:/tmp/rev13$ tar -czvf day01.md day02.md notes.tar.gz && ls -la
day02.md
tar: notes.tar.gz: Cannot stat: No such file or directory
tar: Exiting with failure status due to previous errors

second@DESKTOP-I6EEPPQ:/tmp/rev13$ tar -czvf notes.tar.gz day01.md day02.md && ls -la
day01.md
day02.md
total 28
drwxr-xr-x  2 second second 4096 Dec 13 19:49 .
drwxrwxrwt 11 root   root   4096 Dec 13 19:45 ..
-rw-r--r--  1 second second 3499 Dec 13 19:46 day01.md
-rw-r--r--  1 second second 7086 Dec 13 19:45 day02.md
-rw-r--r--  1 second second 7374 Dec 13 19:49 notes.tar.gz

second@DESKTOP-I6EEPPQ:/tmp/rev13$ tar -tzvf notes.tar.gz
-rw-r--r-- second/second  3499 2026-12-13 19:46 day01.md
-rw-r--r-- second/second  7086 2026-12-13 19:45 day02.md

second@DESKTOP-I6EEPPQ:/tmp/rev13$ mkdir out && tar -xzvf notes.tar.gz -C out
day01.md
day02.md
second@DESKTOP-I6EEPPQ:/tmp/rev13$ cd ~/ops-journey && rm -r /tmp/rev13
```

## 2. 重定向与 `grep -rn` 目录检索

```bash
second@DESKTOP-I6EEPPQ:/tmp/rev13$ ls -d ~/ops-journey /no_such_dir > ok.log 2> err.log && cat ok.log err.log
# 注：因 ls 报错退出码非 0，&& 截断了后面的 cat；单独 cat ok.log err.log 正常输出：
second@DESKTOP-I6EEPPQ:/tmp/rev13$ cat ok.log err.log
/home/second/ops-journey
ls: cannot access '/no_such_dir': No such file or directory

second@DESKTOP-I6EEPPQ:/tmp/rev13$ ls -d ~/ops-journey /no_such_dir &> all.log
second@DESKTOP-I6EEPPQ:/tmp/rev13$ cat all.log
ls: cannot access '/no_such_dir': No such file or directory
/home/second/ops-journey
```

```bash
# 使用管道排除 .git（更推荐参数：grep -inr --exclude-dir=.git "cron" ~/ops-journey）
second@DESKTOP-I6EEPPQ:/tmp/rev13$ grep -inr "cron" ~/ops-journey | grep -v ".git"
/home/second/ops-journey/record/day12.md:3:## 1. `cron` 定时任务实战
...
/home/second/ops-journey/WEEKLY_PLAN.md:45:#### W03（2026-12-14 ~ 2026-12-20）：`systemd`、`cron` 定时任务与 Bash 语法基础
```

## 3. 日志统计、`sed` 精准改配置与 `diff`

```bash
second@DESKTOP-I6EEPPQ:/tmp/rev13$ grep -iE "error|fail|warning" /var/log/syslog | awk '{print $3}' | sed 's/\[[0-9]*\]://' | sort | uniq -c | sort -nr | head -n 5
     23 wsl-pro-service
     18 kernel:
      2 systemd
      2 snapd
      1 apt.systemd.daily
```
*(调试发现：无 PID 的 `kernel:` 未去掉末尾冒号；改进写法见勘误。)*

```bash
second@DESKTOP-I6EEPPQ:/tmp/rev13$ sed '/^[[:space:]]*#/d;/^[[:space:]]*$/d' /etc/login.defs | head -n 8
MAIL_DIR        /var/mail
FAILLOG_ENAB            yes
LOG_UNKFAIL_ENAB        no
LOG_OK_LOGINS           no
SYSLOG_SU_ENAB          yes
SYSLOG_SG_ENAB          yes
FTMP_FILE       /var/log/btmp
SU_NAME         su

second@DESKTOP-I6EEPPQ:/tmp/rev13$ echo -e "port=80\nhost=localhost\nbackup_port=8080" > exam.conf
second@DESKTOP-I6EEPPQ:/tmp/rev13$ sed -i.bak '/^port=/s/port=80/port=9000/' exam.conf
second@DESKTOP-I6EEPPQ:/tmp/rev13$ diff -u exam.conf.bak exam.conf
--- exam.conf.bak       2026-12-13 20:18:28.211157726 +0800
+++ exam.conf   2026-12-13 20:19:41.171616036 +0800
@@ -1,3 +1,3 @@
-port=80
+port=9000
 host=localhost
 backup_port=8080
```

## 4. `systemd` 与 `journalctl`

```bash
second@DESKTOP-I6EEPPQ:/tmp/rev13$ systemctl list-units --type=service --state=running --no-pager
  UNIT                        LOAD   ACTIVE SUB     DESCRIPTION
  cron.service                loaded active running Regular background program proce…
  ...
12 loaded units listed.

second@DESKTOP-I6EEPPQ:/tmp/rev13$ systemctl status cron.service --no-pager
● cron.service - Regular background program processing daemon
     Loaded: loaded (/usr/lib/systemd/system/cron.service; enabled; preset: enabled)
     Active: active (running) since Sun 2026-12-13 19:39:47 CST; 46min ago
   Main PID: 175 (cron)
...

second@DESKTOP-I6EEPPQ:/tmp/rev13$ journalctl -u cron -n 10 --no-pager
...

# 主动用 awk + sort | uniq -c 聚合去重开机错误日志
# 注：想“从第 N 列一直取到行尾”并保留冒号，最简写法是 cut -d' ' -f5-（-f5- 表示第5列到行尾），
# 或用 awk 清空前4列：awk '{$1=$2=$3=$4=""; print $0}'
second@DESKTOP-I6EEPPQ:/tmp/rev13$ journalctl -b -p err --no-pager | awk -F':' '{print $4,$5,$6,$7}' | sort | uniq -c | sort -nr
    129  WSL (180) ERROR  CheckConnection  getaddrinfo() failed  -5
      8  misc dxg  dxgk  dxgkio_query_adapter_info  Ioctl failed
      1  misc dxg  dxgk  dxgkio_is_feature_enabled  Ioctl failed
      1  PCI  Fatal  No config space access function found
      1  PAM unable to dlopen(pam_lastlog.so)  /usr/lib/security/pam_lastlog.so  cannot open shared object file  No such file or directory
      1  PAM adding faulty module  pam_lastlog.so
```

## 5. 软硬链接与 Inode

- 软链接（`ln -s`）绑定**文件名**，硬链接（`ln`）绑定底层 **Inode**；删掉原文件并重建同名新文件后，软链接读出新文件，硬链接读出旧文件。

```bash
second@DESKTOP-I6EEPPQ:/tmp/rev13$ df -ih
Filesystem     Inodes IUsed IFree IUse% Mounted on
...
/dev/sdd          64M   54K   64M    1% /
```

## 6. `cron` 定时任务

- 每 10 分钟：`*/10 * * * *`
- 每天凌晨 3:30：`30 3 * * *`
- 每周一到周五 8:00：`0 8 * * 1-5`
- 完整任务行：`/home/second/ops-journey/scripts/health-check.sh >> /tmp/h.log 2>&1`
  - 原因：`cron` 默认使用 `/bin/sh`（dash），不支持 Bash 专属的 `&>>` 简写。

## 7. Git 救火

- 还原工作区误覆盖：`git restore record/day02.md`
- 撤回误 `git add` 进暂存区：**`git restore --staged password.md`**（误写的 `--source` 是指定从某个历史版本还原）

## 今日勘误与纠错

1. **`tar -czvf` 参数位置手误**：`f` 必须放最后且紧跟**目标压缩包名**；写成 `tar -czvf day01.md day02.md notes.tar.gz` 时把 `day01.md` 当成了压缩包名并覆盖了它（好在是在 `/tmp` 副本里发现的）。
2. **`2>&1` 缺少目标文件**：写成 `ls ... 2>&1 all.log` 时，`all.log` 会被当成 `ls` 的参数；合并重定向必须先写 `> all.log`（或追加 `>> all.log`），再写 `2>&1`。
3. **去掉可选 `[PID]` 与末尾 `:` 的 `sed` 写法**：`s/\[[0-9]*\]*://` 中的 `*` 只修饰了 `]`，对无 PID 的 `kernel:` 失效；最简写法为 **`sed 's/\[[0-9]*\]//; s/://'`**（或扩展正则 `sed -E 's/(\[[0-9]+\])?://'`）。
4. **`grep` 排除目录**：`grep -inr "cron" -v ".git"` 报错是因为 `-v` 是反向过滤内容而非排除目录；排除 `.git` 目录的标准参数是 **`--exclude-dir=.git`**。
5. **Git 撤回暂存区**：是 **`git restore --staged <文件>`**，不是 `--source`。
