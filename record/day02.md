# day02

## 1. 文件列表与权限基础

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey/scripts$ ls -lah ~/ops-journey ~/.ssh
/home/second/.ssh:
total 28K
drwx------  2 second second 4.0K Dec  2 15:11 .
drwxr-x--- 10 second second 4.0K Dec  2 15:22 ..
-rw-------  1 second second   64 Dec  2 15:11 config
-rw-------  1 second second  399 Nov 30 19:21 id_ed25519
-rw-r--r--  1 second second   94 Nov 30 19:21 id_ed25519.pub
-rw-------  1 second second 1.1K Dec  2 15:11 known_hosts
-rw-r--r--  1 second second  142 Nov 30 19:22 known_hosts.old

/home/second/ops-journey:
total 60K
drwxr-xr-x  4 second second 4.0K Dec  2 16:20 .
drwxr-x--- 10 second second 4.0K Dec  2 15:22 ..
drwxr-xr-x  8 second second 4.0K Dec  1 12:57 .git
-rw-r--r--  1 second second  369 Dec  2 15:24 README.md
-rw-r--r--  1 second second  31K Dec  2 16:07 WEEKLY_PLAN.md
-rw-r--r--  1 second second 7.8K Dec  2 15:25 day01.md
-rw-r--r--  1 second second    0 Dec  2 16:20 day02.md
drwxr-xr-x  2 second second 4.0K Dec  2 15:48 scripts
```

- `ls -lah` 列出目录内容：
  - `-l`：显示详细信息，各列依次为 **权限、硬链接数、所有者、用户组、大小、修改时间、文件名**
  - `-a`：显示包含 `.` 开头的隐藏文件
  - `-h`：以人类可读的单位显示大小（如 `K`、`M`）
- 权限列解析（以 `drwxr-xr-x` 为例，拆为 `d | rwx | r-x | r-x`）：
  - 第 1 位表示文件类型（`d` 目录、`-` 普通文件、`l` 软链接）
  - 第 2–4 位、5–7 位、8–10 位分别表示 **所有者（User）**、**同组用户（Group）**、**其他人（Others）** 的权限
  - `r`、`w`、`x` 分别表示 **读（4）**、**写（2）**、**执行（1）** 权限（对目录而言，`x` 表示能否 `cd` 进入该目录）
  - 可看作 3 位二进制数再转为八进制，例如 `r-x` 即 `101` = `5`、`rwx` 即 `111` = `7`

## 2. 创建目录与文件

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ mkdir record
second@DESKTOP-I6EEPPQ:~/ops-journey$ touch record/day03.md
mv day01.md day02.md record/
```

- `mkdir`：创建目录
- `touch`：更新文件时间戳；若文件不存在，则创建一个空文件
- `mv`：移动文件
- 补充：`rmdir` 可删除**空目录**

## 3. 编写脚本与执行权限（`chmod` / Shebang）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ cat <<'EOF'> ~/ops-journey/scripts/day02review.sh
#!/bin/bash
echo "Hello World by second $(uptime)"
EOF

second@DESKTOP-I6EEPPQ:~/ops-journey$ ./scripts/day02review.sh
bash: ./scripts/day02review.sh: Permission denied

second@DESKTOP-I6EEPPQ:~/ops-journey$ bash scripts/day02review.sh
Hello World by second  16:46:09 up  1:32,  1 user,  load average: 0.10, 0.06, 0.05

second@DESKTOP-I6EEPPQ:~/ops-journey$ chmod +x scripts/day02review.sh
second@DESKTOP-I6EEPPQ:~/ops-journey$ ./scripts/day02review.sh
Hello World by second  16:46:51 up  1:32,  1 user,  load average: 0.05, 0.05, 0.05

second@DESKTOP-I6EEPPQ:~/ops-journey$ chmod -x scripts/day02review.sh
second@DESKTOP-I6EEPPQ:~/ops-journey$ ./scripts/day02review.sh
bash: ./scripts/day02review.sh: Permission denied
```

- `cat <<'EOF'> 文件`：通过 Here Document 向指定文件写入多行文本，输入 `EOF` 时结束；`EOF` 加单引号可防止写入时提前展开 `$(...)` 或 `$变量`
- `echo`：打印输出（类似 `cout` 和 `print`）
- `$(命令)`：**命令替换**，会先运行括号里的命令，再用输出结果替换掉该位置文本（单独的 `$` 是引用变量，如 `$USER`）
- `#!/bin/bash`（Shebang）：直接运行 `./脚本` 时，告诉 Linux 内核调用哪个解释器来执行下面的代码
- 权限与运行方式：
  - 创建普通文件时默认权限通常为 `644`（取决于 `umask`，默认 `0022`），可用 `chmod` 修改，例如 `chmod 755 ~/ops-journey/scripts/day02review.sh`
  - `chmod +x` 为文件增加**执行（`x`）**权限，`chmod -x` 移除执行权限
  - 直接通过 `./脚本` 运行必须有 `x` 权限，否则报 `Permission denied`
  - 使用 `bash 脚本` 运行时，是将文件内容作为参数交给 `bash` 读取解释，因此只需 `r`（读）权限即可执行

## 4. 后台进程与信号终止（`&` / `ps` / `kill`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ sleep 300 & ps -ef | grep [s]leep
[1] 27466
second     27466     600  0 17:14 pts/5    00:00:00 sleep 300

second@DESKTOP-I6EEPPQ:~/ops-journey$ kill 27466
[1]+  Terminated              sleep 300

second@DESKTOP-I6EEPPQ:~/ops-journey$ ps -ef | grep sleep
second     27713     600  0 17:15 pts/5    00:00:00 grep --color=auto sleep
```

- `&`：将命令放到后台运行（返回作业号 `[1]` 和进程号 PID `27466`）
- `ps -ef`：列出系统当前进程，配合 `grep` 筛选；写成 `grep [s]leep` 可以避免把 `grep` 自身这条进程也匹配出来（对比最后一行 `grep sleep` 就匹配出了自身）
- `kill PID`：默认向进程发送 `SIGTERM (15)` 信号请求其正常退出，由系统回收进程占用的内存与资源

---

## 附录：WSL2 镜像网络与 GitHub SSH 443 端口穿透（兼容代理 TUN 模式）

> 在 Gemini 指导下解决了 GitHub 与代理 TUN 模式的冲突问题，暂不属于当前基础阶段内容，仅收录备查。

### 核心问题与根因
1. **WSL2 默认 NAT 网络与 Windows 代理冲突**：开启代理软件的 TUN（虚拟网卡）模式时，WSL2 默认的 NAT 桥接网络容易出现路由环路或流量被拦截，导致 `git push` 或 `ssh` 连接超时。
2. **默认 SSH 22 端口受限**：部分代理规则或校园网/公共网络会拦截标准 SSH 端口（`22`），但对 HTTPS 常用的 **`443` 端口**放行。

### 防御性架构配置（从源头消除网络冲突）
1. **开启 WSL2 镜像网络模式（`mirrored`）**：  
   在 Windows 用户目录（`C:\Users\<用户名>\.wslconfig`）中配置镜像网络，让 WSL2 共享宿主机 Windows 的网络栈与代理路由表，避免 NAT 端口转发与 DNS 漂移问题：
   ```ini
   [wsl2]
   networkingMode=mirrored
   ```
   *(修改后需在 Windows 终端执行 `wsl --shutdown` 重启虚拟机生效。)*

2. **将 GitHub SSH 流量重定向至 443 端口**：  
   GitHub 官方提供了支持 SSH 协议的 443 端口域名 `ssh.github.com`。配置 `~/.ssh/config`（权限设为 `600`），让发往 `github.com` 的 Git/SSH 请求走 `443` 端口：
   ```text
   Host github.com
       Hostname ssh.github.com
       Port 443
       User git
       IdentityFile ~/.ssh/id_ed25519
   ```

### 权限安全边界与验证
- **密钥目录与文件权限规范**（SSH 客户端强制校验，权限过宽会直接拒绝连接）：
  - `~/.ssh` 目录：`700`（`drwx------`）
  - 私钥 `id_ed25519` 与配置文件 `config`：`600`（`-rw-------`）
  - 公钥 `id_ed25519.pub`：`644`（`-rw-r--r--`）
- **连通性验收命令**：
  ```bash
  ssh -T git@github.com
  ```
  返回 `Hi secondzf! You've successfully authenticated, but GitHub does not provide shell access.` 即表示全链路贯通，可在开启 TUN 代理的情况下正常执行 `git push`。
