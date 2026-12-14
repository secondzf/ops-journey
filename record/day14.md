# day14

> 本日内容：模拟线上故障现场盲排实战（`/tmp/incident_lab`，6 张工单）

## 1. Ticket 1：修复脚本执行权限与失效软链接

```bash
second@DESKTOP-I6EEPPQ:/tmp/incident_lab$ ./bin/deploy.sh
bash: ./bin/deploy.sh: Permission denied

second@DESKTOP-I6EEPPQ:/tmp/incident_lab$ stat bin/deploy.sh
  File: bin/deploy.sh
  Size: 118             Blocks: 8          IO Block: 4096   regular file
  Access: (0644/-rw-r--r--)  Uid: ( 1000/  second)   Gid: ( 1000/  second)

second@DESKTOP-I6EEPPQ:/tmp/incident_lab$ chmod +x bin/deploy.sh
second@DESKTOP-I6EEPPQ:/tmp/incident_lab$ ./bin/deploy.sh
Reading config from /tmp/incident_lab/conf/current.conf...
cat: /tmp/incident_lab/conf/current.conf: No such file or directory

second@DESKTOP-I6EEPPQ:/tmp/incident_lab/conf$ ls -la
total 12
drwxrwxrwx 2 second second 4096 Dec 14 11:57 .
drwxrwxrwx 7 second second 4096 Dec 14 11:57 ..
-rw-rw-rw- 1 second second  130 Dec 14 11:57 app.conf
lrwxrwxrwx 1 second second   36 Dec 14 11:57 current.conf -> /tmp/incident_lab/conf/prod.conf.old

# 先在 link_try/ 备份试验，再回 conf/ 重建软链接指向 app.conf
second@DESKTOP-I6EEPPQ:/tmp/incident_lab/conf$ rm current.conf && ln -s app.conf current.conf
second@DESKTOP-I6EEPPQ:/tmp/incident_lab$ ./bin/deploy.sh
Reading config from /tmp/incident_lab/conf/current.conf...
# Service Configuration
   # Indented comment: do not touch backup_port

host=127.0.0.1
port=8080
backup_port=80800
debug=true
```

## 2. Ticket 2：`sed` 安全改配置与 `diff` 核对

```bash
second@DESKTOP-I6EEPPQ:/tmp/incident_lab/conf$ sed '/^[[:space:]]*#/d;/^[[:space:]]*$/d' app.conf
host=127.0.0.1
port=8080
backup_port=80800
debug=true

# 调试记录：未写行尾 $ 导致 port=8080 被误改成了 port=909080，随后修正并 diff 核对
second@DESKTOP-I6EEPPQ:/tmp/incident_lab/conf$ sed -i.bak '/^port=/s/port=80/port=9090/' app.conf
second@DESKTOP-I6EEPPQ:/tmp/incident_lab/conf$ sed -i '/^port=/s/port=909080/port=9090/' app.conf
second@DESKTOP-I6EEPPQ:/tmp/incident_lab/conf$ diff -u app.conf.bak app.conf
--- app.conf.bak        2026-12-14 11:57:47.342341038 +0800
+++ app.conf    2026-12-14 12:26:56.570454050 +0800
@@ -2,6 +2,6 @@
    # Indented comment: do not touch backup_port
    
 host=127.0.0.1
-port=8080
+port=9090
 backup_port=80800
 debug=true
```

## 3. Ticket 3：二进制载荷识别与 Base64 解码

```bash
second@DESKTOP-I6EEPPQ:/tmp/incident_lab/secrets$ file payload.bin
payload.bin: data

second@DESKTOP-I6EEPPQ:/tmp/incident_lab/secrets$ strings payload.bin
GARBAGE_DATA
TOKEN_PAYLOAD=SU5DSURFTlRfQ0xFQVJfQ09ERT1PUFMyMDI2X1JFQURZ

second@DESKTOP-I6EEPPQ:/tmp/incident_lab$ echo "SU5DSURFTlRfQ0xFQVJfQ09ERT1PUFMyMDI2X1JFQURZ" | base64 -d
INCIDENT_CLEAR_CODE=OPS2026_READY
```

## 4. Ticket 4：归档解压与新格式日志合并统计

```bash
second@DESKTOP-I6EEPPQ:/tmp/incident_lab/logs$ tar -tzvf old_logs.tar.gz
-rw-rw-rw- second/second   151 2026-12-14 11:57 extra.log

second@DESKTOP-I6EEPPQ:/tmp/incident_lab/logs$ mkdir -p extracted && tar -xzvf old_logs.tar.gz -C extracted
second@DESKTOP-I6EEPPQ:/tmp/incident_lab/logs/extracted$ cp -t . ../app.log
second@DESKTOP-I6EEPPQ:/tmp/incident_lab/logs/extracted$ cat app.log extra.log >> all.log
second@DESKTOP-I6EEPPQ:/tmp/incident_lab/logs/extracted$ head -n 1 all.log
2026-12-14 10:00:01 | INFO | api-gw[101] | 200 | 512 | health check ok

# 统计 ERROR 最多的服务模块（去掉 [PID]）
second@DESKTOP-I6EEPPQ:/tmp/incident_lab/logs/extracted$ grep -i "ERROR" all.log | awk -F'|' '{print $3}' | sed 's/\[[0-9]*\]//' | sort | uniq -c | sort -nr
      4  auth-svc 
      2  db-proxy 
      1  api-gw 

# 统计所有 ERROR 行响应字节数总和
second@DESKTOP-I6EEPPQ:/tmp/incident_lab/logs/extracted$ grep -i "ERROR" all.log | awk -F'|' '{ sum += $5 } END { print sum }'
896
```

## 5. Ticket 5：定位 4096 字节隐藏异常文件

```bash
second@DESKTOP-I6EEPPQ:/tmp/incident_lab$ find cache -type f -size 4096c
cache/.anomaly_4096
second@DESKTOP-I6EEPPQ:/tmp/incident_lab$ head -n 1 cache/.anomaly_4096
FLAG_LARGE_CACHE_FOUND
```

## 6. Ticket 6：审查并修复 `cron.job` 与 `mock.service`

```bash
# 修复前先做备份
second@DESKTOP-I6EEPPQ:/tmp/incident_lab$ mkdir -p backup && cp -t backup cron.job mock.service

# 原 cron.job 问题：
# * */4 * * * scripts/cleanup.sh > /tmp/clean.log 2&>1
# 1) * */4 会在每4小时的那一小时内每分钟跑60次 -> 改为 0 */4 * * *
# 2) 相对路径 scripts/cleanup.sh -> 改为绝对路径 /tmp/incident_lab/scripts/cleanup.sh
# 3) > 为覆盖且 2&>1 语法错误 -> 改为 >> /tmp/clean.log 2>&1

# 原 mock.service 问题：
# ExecStart=bin/deploy.sh（相对路径）-> ExecStart=/tmp/incident_lab/bin/deploy.sh
# Restart=no -> Restart=always（并补上 RestartSec=3）
```

## 今日勘误与纠错

1. **直接覆盖重建软链接**：除了先 `rm` 再 `ln -s`，也可以直接用 **`ln -sf 新目标 软链接名`** 一步强制替换。
2. **`sed` 替换未锚定行尾**：`s/port=80/port=9090/` 把 `port=8080` 改成了 `port=909080`，写配置替换必须锚定整行 `s/^port=8080$/port=9090/`。
3. **`base64` 别忘解码**：看到 `strings` 捞出的 Base64 字符串（末尾或特征明显），记得接 `| base64 -d` 还原明文，不能直接当成最终密码。
4. **`find` 筛选文件大小加 `-type f`**：不加 `-type f` 时会把刚好占 4096 字节的目录本身也搜出来。
5. **`cron.job` 与 `mock.service` 细节**：`cron` 中必须使用**绝对路径**；`systemd` 的 `Restart=` 只认 `always` / `on-failure` / `no`，**不认 `yes`**。
6. **`sed` 替换含 `/` 路径的技巧**：可用 `#` 或 `|` 替代 `/` 作为分隔符，免去大量转义，例如 `sed -i 's#^ExecStart=.*#ExecStart=/tmp/incident_lab/bin/deploy.sh#' mock.service`。
