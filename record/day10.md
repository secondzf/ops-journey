# day10

## 1. `sed` 精准改配置与 `diff` 差异对比

```bash
second@DESKTOP-I6EEPPQ:/tmp/sed_lab$ cat app.conf
# App Configuration
host=localhost
port=80
backup_port=8080
debug=true

second@DESKTOP-I6EEPPQ:/tmp/sed_lab$ sed -i.bak 's/^port=80$/port=9000/' app.conf
second@DESKTOP-I6EEPPQ:/tmp/sed_lab$ ls -la
total 16
drwxr-xr-x  2 second second 4096 Dec 10 19:58 .
drwxrwxrwt 11 root   root   4096 Dec 10 19:46 ..
-rw-r--r--  1 second second   73 Dec 10 19:58 app.conf
-rw-r--r--  1 second second   71 Dec 10 19:44 app.conf.bak

second@DESKTOP-I6EEPPQ:/tmp/sed_lab$ sed -i '/^host=/s/localhost/0.0.0.0/' app.conf
second@DESKTOP-I6EEPPQ:/tmp/sed_lab$ sed -i '1a\env=prod' app.conf
second@DESKTOP-I6EEPPQ:/tmp/sed_lab$ cat app.conf
# App Configuration
env=prod
host=0.0.0.0
port=9000
backup_port=8080
debug=true

second@DESKTOP-I6EEPPQ:/tmp/sed_lab$ diff -u app.conf.bak app.conf
--- app.conf.bak        2026-12-10 19:44:59.827029773 +0800
+++ app.conf    2026-12-10 20:10:44.966365707 +0800
@@ -1,5 +1,6 @@
 # App Configuration
-host=localhost
-port=80
+env=prod
+host=0.0.0.0
+port=9000
 backup_port=8080
 debug=true
```

- `sed -i.bak 's/^port=80$/port=9000/'`：原地修改并自动生成 `.bak` 备份；用 `^...$` 锚定整行防止误伤 `backup_port=8080`
- `sed -i '/^host=/s/localhost/0.0.0.0/'`：在操作 `s` 前加地址条件 `/^host=/`，只修改符合条件的行（与 `awk` 的“条件 + 动作”思路一致）
- `sed -i '1a\env=prod'`：在第 1 行后插入新行（`a` 为在行后追加，`i` 为在行前插入）
- `diff -u 旧文件 新文件`：对比文件差异；输出顶部 `---` 对应 `-` 行的来源文件，`+++` 对应 `+` 行的来源文件

## 2. `systemd` 服务管理与 `journalctl` 日志初体验

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ systemctl list-units --type=service --state=running --no-pager
  UNIT                     LOAD   ACTIVE SUB     DESCRIPTION
  cron.service             loaded active running Regular background progr…
  dbus.service             loaded active running D-Bus System Message Bus
  getty@tty1.service       loaded active running Getty on tty1
  polkit.service           loaded active running Authorization Manager
  rsyslog.service          loaded active running System Logging Service
  systemd-journald.service loaded active running Journal Service
  systemd-logind.service   loaded active running User Login Management
  systemd-resolved.service loaded active running Network Name Resolution
  systemd-timesyncd.servi… loaded active running Network Time Synchroniza…
  systemd-udevd.service    loaded active running Rule-based Manager for D…
  unattended-upgrades.ser… loaded active running Unattended Upgrades Shut…
  user@1000.service        loaded active running User Manager for UID 1000

Legend: LOAD   → Reflects whether the unit definition was properly loaded.
        ACTIVE → The high-level unit activation state, i.e. generalization of SUB.
        SUB    → The low-level unit activation state, values depend on unit type.

12 loaded units listed.
```

- `systemctl list-units --type=service --state=running --no-pager`：列出当前正在运行（`running`）的所有系统服务（`--no-pager` 避免分页器刷屏）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ systemctl status cron.service --no-pager
● cron.service - Regular background program processing daemon
     Loaded: loaded (/usr/lib/systemd/system/cron.service; enabled; preset: enabled)
     Active: active (running) since Thu 2026-12-10 18:30:15 CST; 1h 58min ago
       Docs: man:cron(8)
   Main PID: 161 (cron)
      Tasks: 1 (limit: 9331)
     Memory: 748.0K (peak: 2.6M)
        CPU: 31ms
     CGroup: /system.slice/cron.service
             └─161 /usr/sbin/cron -f -P
```

- `systemctl status <服务名>`：查看服务详情——`Loaded` 行给出 unit 配置文件路径与当前是否开机自启（`enabled`/`disabled`）；`Active` 行显示运行状态与已持续时间，并在底部附带最近几条日志

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ journalctl -u systemd-resolved -n 5 --no-pager
Dec 10 20:29:19 DESKTOP-I6EEPPQ systemd-resolved[109]: Clock change detected. Flushing caches.
...

second@DESKTOP-I6EEPPQ:~/ops-journey$ journalctl -b -p err -n 5 --no-pager
Dec 10 20:29:32 DESKTOP-I6EEPPQ unknown: WSL (181) ERROR: CheckConnection: getaddrinfo() failed: -5
...
```

- `journalctl -u <服务名> -n 5 --no-pager`：查看指定服务的最新 5 条日志
- `journalctl -b -p err`：筛选本次开机（`-b`）以来所有错误级别（`-p err`）的日志

## 今日勘误与纠错

1. **`systemctl status` 中的 `enabled` 与 `preset: enabled`**：
   - `Loaded` 行分号后的第一个 `enabled`/`disabled` 才是**当前实际是否开机自启**；后面的 `preset: enabled` 只是系统出厂预设策略。
2. **拼写与临时目录清理**：
   - 笔记原文误拼为 `systemclt`，正确命令是 **`systemctl`**。
   - 记得清理实验目录 `rm -r /tmp/sed_lab`。
