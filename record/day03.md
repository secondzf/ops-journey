# day03

## 1. 核心目录巡检（`/etc` 与 `/var/log`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ ls -la /etc | head -n 20
total 824
drwxr-xr-x 89 root root       4096 Dec  3 20:01 .
drwxr-xr-x 28 root root       4096 Dec  3 19:46 ..
-rw-------  1 root root          0 Sep  8 08:13 .pwd.lock
-rw-r--r--  1 root root        862 Sep  8 08:12 .resolv.conf.systemd-resolved.bak
-rw-r--r--  1 root root        208 Sep  8 08:13 .updated
drwxr-xr-x  2 root root       4096 Sep  8 08:15 PackageKit
drwxr-xr-x  7 root root       4096 Sep  8 08:14 X11
-rw-r--r--  1 root root       3444 Jul  6  2023 adduser.conf
drwxr-xr-x  2 root root       4096 Sep  8 08:15 alternatives
drwxr-xr-x  2 root root       4096 Sep  8 08:14 apparmor
drwxr-xr-x  9 root root       4096 Dec  1 09:54 apparmor.d
drwxr-xr-x  3 root root       4096 Sep  8 08:15 apport
drwxr-xr-x  8 root root       4096 Sep  8 08:15 apt
-rw-r--r--  1 root root       2319 Mar 31  2024 bash.bashrc
-rw-r--r--  1 root root         45 Jan 25  2020 bash_completion
drwxr-xr-x  2 root root       4096 Dec  3 20:01 bash_completion.d
-rw-r--r--  1 root root        367 Aug  2  2022 bindresvport.blacklist
drwxr-xr-x  2 root root       4096 Apr 19  2024 binfmt.d
drwxr-xr-x  2 root root       4096 Sep  8 08:14 byobu

second@DESKTOP-I6EEPPQ:~/ops-journey$ ls -lah /var/log | head -n 10
total 3.1M
drwxrwxr-x   8 root      syslog          4.0K Dec  3 19:46 .
drwxr-xr-x  13 root      root            4.0K Nov 30 12:47 ..
lrwxrwxrwx   1 root      root              39 Sep  8 08:13 README -> ../../usr/share/doc/systemd/README.logs
-rw-r--r--   1 root      root             22K Dec  1 09:54 alternatives.log
drwxr-xr-x   2 root      root            4.0K Dec  3 20:01 apt
-rw-r-----   1 syslog    adm              31K Dec  3 20:17 auth.log
-rw-r--r--   1 root      root            116K Sep  8 08:13 bootstrap.log
-rw-rw----   1 root      utmp               0 Sep  8 08:13 btmp
drwxr-xr-x   2 root      root            4.0K Sep  4 05:11 dist-upgrade
```

- `/etc`：存放系统及软件配置文件
- `/var/log`：存放系统与服务运行日志（如 `auth.log`、`syslog`、`dmesg` 等）
- 配合 `ls` 查看目录，并通过 `| head -n` 截取前几行避免刷屏

## 2. 查看 `/proc` 内核实时信息

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ cat /proc/cpuinfo | head -n 15
processor       : 0
vendor_id       : GenuineIntel
cpu family      : 6
model           : 154
model name      : 12th Gen Intel(R) Core(TM) i5-12500H
stepping        : 3
microcode       : 0xffffffff
cpu MHz         : 3110.399
cache size      : 18432 KB
physical id     : 0
siblings        : 16
core id         : 0
cpu cores       : 8
apicid          : 0
initial apicid  : 0

second@DESKTOP-I6EEPPQ:~/ops-journey$ cat /proc/meminfo | head -n 10
MemTotal:        7972740 kB
MemFree:         5975376 kB
MemAvailable:    6316652 kB
Buffers:           15756 kB
Cached:           457236 kB
SwapCached:            0 kB
Active:            80672 kB
Inactive:        1407788 kB
Active(anon):       3240 kB
Inactive(anon):  1016532 kB
```

- `cat`：读取文件内容并输出到命令行（看大日志时避免直接用 `cat`）
- `/proc/cpuinfo` 和 `/proc/meminfo`：分别是 CPU 和内存的内核实时信息，并非硬盘上的真实文件，但可以像文件一样读取
- 日常运维排查中更多直接使用汇总后的 `lscpu` 和 `free -h`

## 3. 查询命令路径（`which`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ which bash python3 git
/usr/bin/bash
/usr/bin/python3
/usr/bin/git
```

- `which`：按 `$PATH` 环境变量顺序查询命令对应的可执行文件绝对路径，可用于排查多版本冲突或确认环境配置

## 4. 查看文件详细元数据（`stat`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ stat ~/ops-journey/README.md
  File: /home/second/ops-journey/README.md
  Size: 419             Blocks: 8          IO Block: 4096   regular file
Device: 8,48    Inode: 54227       Links: 1
Access: (0644/-rw-r--r--)  Uid: ( 1000/  second)   Gid: ( 1000/  second)
Access: 2026-12-02 17:25:56.830719377 +0800
Modify: 2026-12-02 17:25:56.814008907 +0800
Change: 2026-12-02 17:25:56.814008907 +0800
 Birth: 2026-11-30 19:24:57.724841053 +0800
```

- `stat`：输出文件元数据信息：
  - `Size`：文件实际内容大小（419 字节）
  - `Blocks`：占用的 512B 磁盘块数量（`8 × 512B = 4096B`，即实际占用 4KB 磁盘空间）
  - `IO Block`：文件系统单次 I/O 读写的块大小（4096 字节）
  - `Inode`：文件在文件系统中的唯一标识号
  - `Uid` / `Gid`：所有者与所属组
  - 四个时间依次为：**最后访问（`Access`）**、**内容修改（`Modify`）**、**元数据变动（`Change`）**、**创建时间（`Birth`）**

## 5. 文件查找实战（`find`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ find ~/ops-journey -name "*md"
/home/second/ops-journey/record/day02.md
/home/second/ops-journey/record/day01.md
/home/second/ops-journey/record/day03.md
/home/second/ops-journey/README.md
/home/second/ops-journey/WEEKLY_PLAN.md

second@DESKTOP-I6EEPPQ:~/ops-journey$ find /var/log -type f -size +100k 2>/dev/null
/var/log/dpkg.log
/var/log/syslog
/var/log/kern.log
/var/log/bootstrap.log
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@0006619ee40b5e5c-54222e03ab7d0652.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@000661a124ad5d3c-8e01c36e1c67f628.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@00066178c330b0ea-1b2c0de55be50012.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@000661888ca84274-260f407a6688a8a9.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@c04de7c9d3f14a6290b316a3aa4a4952-0000000000002ee7-000661a151aaf322.journal
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@000661a654cba9e0-a068831f55f63894.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@0006617c8e66fbe2-07b01329bdb60f80.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@000661a151abbf15-283823029258f160.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@000661888b1901d1-df3d4accb90ee203.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@00066178c3538bf6-ffd79747c4d1786e.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@000661b26c11a279-91aa84f72ebf89e6.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@000661a6548d7e23-5908e1c505c67649.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@0006617c77949fd9-87b785a438a7f6d5.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@000661a151d9bc67-f9f0c2818ffa16ca.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@0006618f6144e427-71f246bf8a9a63d5.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system.journal
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@0006617c8e7ce318-5c456a1756af587e.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@000661773b0bc71b-fdeecec5e2f35117.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@000661888cbf150a-6663853e2c4c4f03.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@57bf2d0655c14be6b0e47f3945b6446f-0000000000003a95-000661b950b2575f.journal
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@0006618f617686cd-1d34da3bac8796ff.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000.journal
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@00066189d132994b-b97cd6ad9ee04a6a.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@00066178a2eec321-3000ee9892ee1c8f.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@000661b950b307ba-27efb6a77139a5dc.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@000661b950fa5319-ae4e5c31bd4852a5.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@000661888b3bd6dc-6edaa639010d0003.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@000661773af11c96-1e746867ab40d9ee.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@00066189d118e03f-c5b7e2f13200de5d.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@000661a124e6202e-3a0527342552c8f0.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@0006617c7771fda9-412a8658c4666498.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@0006619ee4395952-1bfddce5080e4c74.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@000661b26c5c7712-a11ad7cfbfbfafbe.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@c04de7c9d3f14a6290b316a3aa4a4952-0000000000003138-000661a151d9bb73.journal
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/system@0006617c87928c40-2dc2f3a2fae90c3e.journal~
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@57bf2d0655c14be6b0e47f3945b6446f-0000000000003ce9-000661b950fa5219.journal
/var/log/journal/5c7bf92e2af74ca3a4cf55ffcf4176ca/user-1000@0006617c87be6911-ca1500747e774564.journal~

second@DESKTOP-I6EEPPQ:~/ops-journey$ find ~/ops-journey -type f -mtime -2
/home/second/ops-journey/record/day02.md
/home/second/ops-journey/record/day01.md
/home/second/ops-journey/record/day03.md
/home/second/ops-journey/.git/objects/52/18ae09ecddf08ef96e23d8307e860439e89d35
/home/second/ops-journey/.git/objects/ec/0618090dd3356453abdbaa57929116785fb617
/home/second/ops-journey/.git/objects/43/6a7ab4231d154bccb52f8706af363a00ea7a03
/home/second/ops-journey/.git/objects/6d/ab0ea46d8a9086dd394fcbfd82bbafeef89b81
/home/second/ops-journey/.git/objects/c6/4b0ab8bbea81750accfb8fe4946672d7dbce98
/home/second/ops-journey/.git/objects/06/480080a29c655d1802749b8e7482a6b8959378
/home/second/ops-journey/.git/objects/89/47c17bc9b667d8dd9848dbc6163b5653e82958
/home/second/ops-journey/.git/objects/3f/e6ee34bc87c56040d21ca73d39149c32157fb1
/home/second/ops-journey/.git/objects/71/272e54d6db6fbbb901bdd4067d52f8003cda03
/home/second/ops-journey/.git/objects/02/674fce4ec8a0c6308ec2905aa9d76de4486f37
/home/second/ops-journey/.git/objects/e6/9de29bb2d1d6434b8b29ae775ad8c2e48c5391
/home/second/ops-journey/.git/index
/home/second/ops-journey/.git/refs/heads/main
/home/second/ops-journey/.git/refs/remotes/origin/main
/home/second/ops-journey/.git/COMMIT_EDITMSG
/home/second/ops-journey/.git/logs/refs/heads/main
/home/second/ops-journey/.git/logs/refs/remotes/origin/main
/home/second/ops-journey/.git/logs/HEAD
/home/second/ops-journey/README.md
/home/second/ops-journey/WEEKLY_PLAN.md
/home/second/ops-journey/scripts/day02review.sh
/home/second/ops-journey/scripts/health-check.sh

second@DESKTOP-I6EEPPQ:~/ops-journey$ find ~/ops-journey -type f -perm /111
/home/second/ops-journey/.git/hooks/pre-receive.sample
/home/second/ops-journey/.git/hooks/update.sample
/home/second/ops-journey/.git/hooks/applypatch-msg.sample
/home/second/ops-journey/.git/hooks/post-update.sample
/home/second/ops-journey/.git/hooks/sendemail-validate.sample
/home/second/ops-journey/.git/hooks/pre-merge-commit.sample
/home/second/ops-journey/.git/hooks/push-to-checkout.sample
/home/second/ops-journey/.git/hooks/pre-commit.sample
/home/second/ops-journey/.git/hooks/pre-rebase.sample
/home/second/ops-journey/.git/hooks/pre-applypatch.sample
/home/second/ops-journey/.git/hooks/commit-msg.sample
/home/second/ops-journey/.git/hooks/prepare-commit-msg.sample
/home/second/ops-journey/.git/hooks/pre-push.sample
/home/second/ops-journey/.git/hooks/fsmonitor-watchman.sample
/home/second/ops-journey/scripts/health-check.sh
```

- `find <目录> <条件>`：按条件递归查找文件
  - `-name "*.md"`：按文件名匹配（`*` 为通配符，建议加引号防止提前展开）
  - `-type f`：按类型筛选（`f` 普通文件、`d` 目录、`l` 软链接）
  - `-size +100k`：按大小筛选（`+` 大于、`-` 小于）
  - `-mtime -2`：按修改时间筛选（`-2` 为最近 2 天内，`+7` 为 7 天前）
  - `-perm /111`：按权限筛选（`/111` 表示任意一位有执行权限；`-perm 755` 表示精确匹配）
  - `2>/dev/null`：屏蔽无权限等错误输出

## 附录——Bandit 记录

- **Level 0 → 1**：`cat readme`
- **Level 1 → 2**：`cat ./-`（加 `./` 防止 `-` 被当成标准输入标记）
- **Level 2 → 3**：`cat ./"--spaces in this filename--"`（带空格和 `--` 开头的文件名，加 `./` 和双引号）
- **Level 3 → 4**：`cd inhere` 后用 `ls -la` 查看隐藏文件，再用 `cat` 读取
- **Level 4 → 5**：用 `file ./*` 批量识别文件类型，找出唯一 `ASCII text` 的人类可读文件（注：`file` 命令会在后续继续练习，此次使用暴力穷举通关）
- **Level 5 → 6（待继续）**：用 `find` 按字节大小（`-size 1033c`，`c` 代表字节）与非可执行权限（`! -executable`）筛选
