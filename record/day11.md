# day11

## 1. 部署自愈型 `systemd` 服务

```bash
second@DESKTOP-I6EEPPQ:/tmp/day11review$ sudo tee /usr/local/bin/heartbeat.sh <<'EOF' >/dev/null
#!/bin/bash
while true; do
    echo "heartbeat alive at $(date '+%Y-%m-%d %H:%M:%S')"
    sleep 5
done
EOF
second@DESKTOP-I6EEPPQ:/tmp/day11review$ sudo chmod +x /usr/local/bin/heartbeat.sh

second@DESKTOP-I6EEPPQ:/tmp/day11review$ sudo tee /etc/systemd/system/heartbeat.service > /dev/null <<'EOF'
[Unit]
Description=Healing Heartbeat Service
After=network.target

[Service]
ExecStart=/usr/local/bin/heartbeat.sh
Type=simple
Restart=always
RestartSec=3
User=second

[Install]
WantedBy=multi-user.target
EOF

second@DESKTOP-I6EEPPQ:/tmp/day11review$ sudo systemctl daemon-reload
second@DESKTOP-I6EEPPQ:/tmp/day11review$ sudo systemctl start heartbeat
second@DESKTOP-I6EEPPQ:/tmp/day11review$ systemctl status heartbeat --no-pager
● heartbeat.service - Healing Heartbeat Service
     Loaded: loaded (/etc/systemd/system/heartbeat.service; disabled; preset: enabled)
     Active: active (running) since Fri 2026-12-11 20:26:52 CST; 2min 51s ago
   Main PID: 25981 (heartbeat.sh)
      Tasks: 2 (limit: 9331)
     Memory: 2.5M (peak: 3.0M)
        CPU: 86ms
     CGroup: /system.slice/heartbeat.service
             ├─25981 /bin/bash /usr/local/bin/heartbeat.sh
             └─26600 sleep 5

second@DESKTOP-I6EEPPQ:/tmp/day11review$ kill -9 25981
second@DESKTOP-I6EEPPQ:/tmp/day11review$ systemctl status heartbeat --no-pager
● heartbeat.service - Healing Heartbeat Service
     Loaded: loaded (/etc/systemd/system/heartbeat.service; disabled; preset: enabled)
     Active: active (running) since Fri 2026-12-11 20:33:07 CST; 28s ago
   Main PID: 27348 (heartbeat.sh)
      Tasks: 2 (limit: 9331)
     Memory: 1.6M (peak: 1.9M)
        CPU: 14ms
     CGroup: /system.slice/heartbeat.service
             ├─27348 /bin/bash /usr/local/bin/heartbeat.sh
             └─27513 sleep 5
```

- **`sudo tee 目标文件 <<'EOF' > /dev/null`**：
  - `sudo echo ... > 系统文件` 会失败，因为 `>` 由普通用户打开，没有系统目录写权限；
  - `sudo tee` 让提权后的 `tee` 直接写系统文件，再用 `> /dev/null` 丢弃终端副本（`/dev/null` 全员可写，无需提权）；
  - `<<'EOF'` 为多行输入重定向（Here Document），直到单独一行的 `EOF` 为止；加单引号防止 `$(date ...)` 提前展开；
  - `date '+%Y-%m-%d %H:%M:%S'` 为日志常用标准时间格式。
- **`.service` 文件结构**（通常只需改简介、命令路径和运行用户）：
  - `[Unit]`：`Description` 服务描述；`After=network.target` 等网络就绪后再启动
  - `[Service]`：`ExecStart` 启动命令（绝对路径）；`Type=simple` 普通前台常驻进程；`Restart=always` / `RestartSec=3` 崩溃后自动拉起；`User=second` 最小权限运行
  - `[Install]`：`WantedBy=multi-user.target` 固定写法，执行 `systemctl enable` 时挂入开机启动队列
- `daemon-reload`：通知 `systemd` 守护进程重新加载修改后的 `.service` 配置（非重启业务服务本身）。
- **`sudo` 使用边界**：修改系统目录（`/etc`、`/usr/local/bin`）或控制全局服务时加 `sudo`；只读查看（`systemctl status`、`journalctl`）以及操作 `~` 和 `/tmp` 时无需 `sudo`。

## 2. 软链接、硬链接与 Inode（`ln -s` / `ln` / `df -ih`）

```bash
second@DESKTOP-I6EEPPQ:/tmp/day11review$ echo "hello ops" > origin.txt
second@DESKTOP-I6EEPPQ:/tmp/day11review$ ln -s origin.txt soft.link
second@DESKTOP-I6EEPPQ:/tmp/day11review$ ln origin.txt hard.link
second@DESKTOP-I6EEPPQ:/tmp/day11review$ ls -li
total 8
3274 -rw-r--r-- 2 second second 10 Dec 11 22:10 hard.link
3274 -rw-r--r-- 2 second second 10 Dec 11 22:10 origin.txt
3272 lrwxrwxrwx 1 second second 10 Dec 11 22:11 soft.link -> origin.txt

second@DESKTOP-I6EEPPQ:/tmp/day11review$ rm origin.txt
second@DESKTOP-I6EEPPQ:/tmp/day11review$ cat soft.link
cat: soft.link: No such file or directory
second@DESKTOP-I6EEPPQ:/tmp/day11review$ cat hard.link
hello ops

second@DESKTOP-I6EEPPQ:/tmp/day11review$ echo "hello world" > origin.txt
second@DESKTOP-I6EEPPQ:/tmp/day11review$ ls -li
total 8
3274 -rw-r--r-- 1 second second 10 Dec 11 22:10 hard.link
3279 -rw-r--r-- 1 second second 12 Dec 11 22:12 origin.txt
3272 lrwxrwxrwx 1 second second 10 Dec 11 22:11 soft.link -> origin.txt

second@DESKTOP-I6EEPPQ:/tmp/day11review$ cat soft.link
hello world
second@DESKTOP-I6EEPPQ:/tmp/day11review$ cat hard.link
hello ops
```

- **软链接（`ln -s`）**：绑定**文件名**（如 `"origin.txt"`）。原文件名被删即断链报错；重建同名新文件（新 Inode `3279`）后，软链接随之指向新文件。
- **硬链接（`ln`）**：直接绑定底层 **Inode**（`3274`）。删除原文件名只是链接数 `-1`，只要还有硬链接存在，数据块就不会被释放；直接用 `>`/`>>` 修改原文件不换 Inode，硬链接会同步看到新内容。
- **`df -ih`**：查看各挂载点 Inode 使用率；排查“硬盘空间未满却报 `No space left on device`”的碎片小文件耗尽问题。

## 附录——真实安全事故复盘启示（服务器攻防案例）

1. **CI/CD 日志绝不打明文敏感信息**：IP、用户名、API Key 全走 Secrets，防止开源部署日志直接把靶子递给扫描器。
2. **SSH 加固不能遗漏边缘机器**：所有公网机器一律关闭密码登录（`PasswordAuthentication no`），只保留指定本机 SSH 公钥。
3. **Key 与财务隔离（控制爆炸半径）**：一项目一 Key 绝不通用；按量计费平台开预算硬上限，云账号尽量绑定低限额专卡。
4. **高耗能/扣费接口必加限流**：登录、发件、调 LLM 接口上线前必须配限流或人机校验，防止被恶意刷爆 CPU 或账单。
5. **基础命令就是安全溯源铁证**：`stat` 看 `Access` 时间查 `.env` 是否被偷读、翻 `/var/log/auth.log` 查暴力破解与异常登录。

## 今日勘误与纠错

1. **配置关键字拼写**：`.service` 文件中是 **`WantedBy=multi-user.target`**（笔记原文误拼为 `WantBy`）。
2. **`/dev/null` 性质**：`/dev/null` 是黑洞设备**文件**，不是文件夹。
3. **系统配置目录路径**：自建服务 unit 文件应放在 **`/etc/systemd/system/`**（实验时曾误写成 `/usr/systemd/system/`）；`systemctl` 关闭分页的参数为 **`--no-pager`**（误拼为 `--no-pages`）。
