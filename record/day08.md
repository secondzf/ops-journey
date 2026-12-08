# day08

## 1. 字符替换与压缩删除（`tr`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ echo "abcde12345" | tr "a-e" "A-E"
ABCDE12345

second@DESKTOP-I6EEPPQ:~/ops-journey$ echo "a1b2   c3d4" | tr -d "1-4" | tr -s ' '
ab cd

second@DESKTOP-I6EEPPQ:~/ops-journey$ echo "abababa" | tr -d "a"
bbb

second@DESKTOP-I6EEPPQ:~/ops-journey$ echo "aaaaaaaaa" | tr -s "a"
a
```

- `tr` 按**单个字符**逐一映射替换（区别于 `sed` 按字符串/单词替换，且只能从标准输入/管道读取）
- `tr -d "字符"`：删除指定字符
- `tr -s "字符"`：将连续重复的同类字符压缩成 1 个

## 2. 目录创建、防呆复制与打包压缩（`mkdir -p` / `cp` / `tar`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ mkdir -p /tmp/day08review && cd /tmp/day08review
second@DESKTOP-I6EEPPQ:/tmp/day08review$ cp ~/ops-journey/record/day01.md ~/ops-journey/record/day02.md && ls -la
total 8
drwxr-xr-x  2 second second 4096 Dec  8 22:06 .
drwxrwxrwt 11 root   root   4096 Dec  8 22:06 ..

second@DESKTOP-I6EEPPQ:/tmp/day08review$ git -C ~/ops-journey restore record/day02.md
second@DESKTOP-I6EEPPQ:/tmp/day08review$ head -n 1 ~/ops-journey/record/day02.md
# day02

second@DESKTOP-I6EEPPQ:/tmp/day08review$ cp -t . ~/ops-journey/record/day01.md ~/ops-journey/record/day02.md && ls -la
total 28
drwxr-xr-x  2 second second 4096 Dec  8 22:09 .
drwxrwxrwt 11 root   root   4096 Dec  8 22:06 ..
-rw-r--r--  1 second second 9735 Dec  8 22:09 day01.md
-rw-r--r--  1 second second 7086 Dec  8 22:09 day02.md
```

- `mkdir -p`：自动创建缺失的父目录，且目标已存在时不报错
- `cp` 常见用法与防呆：
  - `cp file1 file2`：复制并覆盖 `file2`（前面漏写 `.` 导致 `day01.md` 覆盖了 `day02.md`，靠 `git restore` 救回）
  - `cp -t 目标目录 file1 file2 ...`：把目标目录固定写在最前面，彻底防止漏写 `.` 导致互相覆盖（`mv -t` 同理）
  - `cp -r`：递归复制目录；`cp -a`：保留原权限、时间戳与软链接完整备份

```bash
second@DESKTOP-I6EEPPQ:/tmp/day08review$ tar -czvf notes.tar.gz day01.md day02.md
day01.md
day02.md

second@DESKTOP-I6EEPPQ:/tmp/day08review$ tar -tzvf notes.tar.gz
-rw-r--r-- second/second  9735 2026-12-08 22:09 day01.md
-rw-r--r-- second/second  7086 2026-12-08 22:09 day02.md

second@DESKTOP-I6EEPPQ:/tmp/day08review$ mkdir out && tar -xzvf notes.tar.gz -C out
day01.md
day02.md

second@DESKTOP-I6EEPPQ:/tmp/day08review$ ls -la out
total 28
drwxr-xr-x 2 second second 4096 Dec  8 22:21 .
drwxr-xr-x 3 second second 4096 Dec  8 22:21 ..
-rw-r--r-- 1 second second 9735 Dec  8 22:09 day01.md
-rw-r--r-- 1 second second 7086 Dec  8 22:09 day02.md
```

- `tar` 常用参数（`f` 必须放最后，紧跟文件名）：
  - `-c` 打包、`-t` 仅查看包内列表不解压、`-x` 解包
  - `-z` 调用 `gzip` 压缩/解压、`-v` 显示过程、`-C` 指定解压目标目录
- 单文件压缩与解包区分：`.gz` 用 `gzip -d`、`.bz2` 用 `bzip2 -d`、`.tar` 用 `tar -xf`，遇到无后缀文件先用 `file` 判断真实类型

## 3. 日志报错模块统计完整版

```bash
second@DESKTOP-I6EEPPQ:/tmp/day08review$ grep -iE "warning|error|fail" /var/log/syslog | awk '{print $3}' | sed 's/\[[0-9]*\]//' | tr -d ':' | sort | uniq -c | sort -nr | head -n 5
    193 wsl-pro-service
    113 kernel
     18 python3
     12 systemd
      7 snapd
```

- 管道顺序：**先 `grep` 筛整行报错 → 再 `awk` 取第 3 列服务名 → `sed` 剥掉 `[PID]` → `tr -d ':'` 去掉末尾冒号 → `sort | uniq -c | sort -nr` 排序统计**

## 4. Git 救火还原常用命令

- `git -C <仓库路径> ...`：不用 `cd` 进仓库，直接对指定路径的 Git 仓库执行命令
- `git restore <文件>`：丢弃工作区误改/误删，从最近一次提交无损还原该文件（前提是该文件此前已 `commit` 过）
- `git restore --staged <文件>`：若不小心 `git add` 进了暂存区（比如误添了密码文件），将其撤回暂存区（不删本地文件内容）

## 附录——Bandit 记录（Level 11–12）

- **Level 11 → 12**：ROT13 字母位移密码，用 `tr 'A-Za-z' 'N-ZA-Mn-za-m'` 直接还原
- **Level 12 → 13**：`xxd -r` 将十六进制转储还原成二进制文件，再反复用 `file` 识别层层嵌套的 `gzip` / `bzip2` / `tar` 格式并逐层解压

## 今日勘误与纠错

1. **`tr` 与 `sed` 的替换粒度区别**：`tr` 是**按单个字符逐一映射**（不是按词替换），且只能读标准输入/管道，不能直接在末尾跟文件名。
2. **`cp` 漏写目标路径事故**：`cp A B` 只有两个参数时会直接用 `A` 覆盖 `B`；用 `cp -t <目标目录> A B` 可从语法上避免漏写 `.` 引起的误覆盖。
3. **拼写细节**：压缩工具名为 `gzip`（非 `gizp`）；`tar` 中 `-c` 负责打包，`-z` 才负责调用 `gzip` 压缩。
