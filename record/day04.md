# day04

## 1. 用户身份与权限匹配逻辑（`id` / `groups`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey/record$ id && groups
uid=1000(second) gid=1000(second) groups=1000(second),4(adm),24(cdrom),27(sudo),30(dip),46(plugdev),100(users)
second adm cdrom sudo dip plugdev users
```

- `id`：输出 UID、主组 GID 及所有所属组；`groups` 只输出所属组名
- 权限判定流程（用户视角 + 文件视角）：
  1. 先核对当前用户 UID 是否为文件的所有者（User），命中则按第 1 组权限执行（参见 `day02.md`）；
  2. 否则核对用户的 `groups` 是否包含文件的所属组（Group），命中则按第 2 组权限执行；
  3. 都不命中则走第 3 组（Others）权限

## 2. 查看系统用户与组表（`/etc/passwd` / `/etc/group`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey/record$ grep second /etc/passwd
second:x:1000:1000:,,,:/home/second:/bin/bash

second@DESKTOP-I6EEPPQ:~/ops-journey/record$ grep second /etc/group
adm:x:4:syslog,second
cdrom:x:24:second
sudo:x:27:second
dip:x:30:second
plugdev:x:46:second
users:x:100:second
second:x:1000:

second@DESKTOP-I6EEPPQ:~/ops-journey/record$ head -n 5 /etc/passwd
root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
bin:x:2:2:bin:/bin:/usr/sbin/nologin
sys:x:3:3:sys:/dev:/usr/sbin/nologin
sync:x:4:65534:sync:/bin:/bin/sync
```

- `/etc/passwd` 字段依次为：`用户名 : 密码占位(x) : UID : GID : 备注 : 家目录 : 默认 Shell`
- `/etc/group` 记录用户组及成员列表（`id` / `groups` 的底层数据源）
- 安全审计重点：检查是否有本应为 `nologin` 的服务账号被修改，或是否有陌生账号的 UID 为 `0`（拥有 `root` 权限）

## 3. `umask`、`chown` 与 `sudo -l` 实战

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey/record$ mkdir -p /tmp/perm_lab && cd /tmp/perm_lab
second@DESKTOP-I6EEPPQ:/tmp/perm_lab$ umask
0022
second@DESKTOP-I6EEPPQ:/tmp/perm_lab$ touch default.txt
second@DESKTOP-I6EEPPQ:/tmp/perm_lab$ umask 0077
second@DESKTOP-I6EEPPQ:/tmp/perm_lab$ touch secret.txt
second@DESKTOP-I6EEPPQ:/tmp/perm_lab$ ls -l
total 0
-rw-r--r-- 1 second second 0 Dec  4 22:58 default.txt
-rw------- 1 second second 0 Dec  4 22:58 secret.txt
second@DESKTOP-I6EEPPQ:/tmp/perm_lab$ umask 0022

second@DESKTOP-I6EEPPQ:/tmp/perm_lab$ chmod 644 default.txt
second@DESKTOP-I6EEPPQ:/tmp/perm_lab$ sudo chown root:root default.txt
second@DESKTOP-I6EEPPQ:/tmp/perm_lab$ ls -l default.txt
-rw-r--r-- 1 root root 0 Dec  4 22:58 default.txt
second@DESKTOP-I6EEPPQ:/tmp/perm_lab$ echo "test" >> default.txt
bash: default.txt: Permission denied
second@DESKTOP-I6EEPPQ:/tmp/perm_lab$ sudo chown second:second default.txt
second@DESKTOP-I6EEPPQ:/tmp/perm_lab$ echo "test" >> default.txt

second@DESKTOP-I6EEPPQ:/tmp/perm_lab$ sudo -l
Matching Defaults entries for second on DESKTOP-I6EEPPQ:
    env_reset, mail_badpass,
    secure_path=/usr/local/sbin\:/usr/local/bin\:/usr/sbin\:/usr/bin\:/sbin\:/bin\:/snap/bin, use_pty

User second may run the following commands on DESKTOP-I6EEPPQ:
    (ALL : ALL) ALL
```

- `umask`：默认权限掩码，从基准权限中扣除对应位（目录 `777 - 022 = 755`，文件 `666 - 022 = 644`）；仅影响之后新建的文件，不改变已有文件
- `chown`：修改文件的所有者与所属组，会改变当前用户落入的权限档位
- `sudo -l`：查看当前用户可切换的 `(用户 : 组)` 及被允许执行的 `sudo` 命令范围

## 4. 识别文件真实类型（`file`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ file ~/ops-journey/README.md ~/ops-journey/scripts/health-check.sh
/home/second/ops-journey/README.md:               Unicode text, UTF-8 text
/home/second/ops-journey/scripts/health-check.sh: Bourne-Again shell script, ASCII text executable
```

- `file`：读取文件头部特征识别真实类型（纯文本如 `Unicode text` / `ASCII text`，可执行脚本如 `Bourne-Again shell script`）

## 5. `find` 补充条件

- `-user <用户名>`：按文件所有者筛选
- `-group <组名>`：按文件所属组筛选
- 从 `/` 开始搜索时可做全盘筛选，配合 `2>/dev/null` 屏蔽无权限报错

## 附录——Bandit 记录（Level 5–7）

- **Level 5 → 6**：`find -size 1033c -not -perm /111` 定位 `./maybehere07/.file2`（`c` 按字节匹配，排除可执行文件）
- **Level 6 → 7**：`find / -size 33c -user bandit7 2>/dev/null` 全盘筛选（也可加 `-group bandit6`），屏蔽无权限报错后读取目标文件
- **Level 7 → 8**：`grep "millionth" data.txt` 从 4M 大文件中直接检索关键词
