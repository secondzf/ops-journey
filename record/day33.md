# Day 33 — PostgreSQL 安装、核心配置与权限隔离（W12）

今日目标：在 VPS 上安装 PostgreSQL 16，理解 `postgresql.conf` 与 `pg_hba.conf` 的分工，创建最小权限业务用户与业务库，并实测“授权连接 vs 未授权拦截”。

---

## 1. 安装 PostgreSQL 与检查基础状态

```bash
sudo apt update && sudo apt install -y postgresql postgresql-contrib
```

查看服务、监听端口与版本目录：

```bash
sudo systemctl status postgresql --no-pager -n 5
```
```text
● postgresql.service - PostgreSQL RDBMS
     Loaded: loaded (/usr/lib/systemd/system/postgresql.service; enabled; preset: enabled)
     Active: active (exited) since Sat 2027-01-02 10:20:14 UTC; 1min 58s ago
   Main PID: 53737 (code=exited, status=0/SUCCESS)
```
> 注：Ubuntu 上 `postgresql.service` 显示 `active (exited)` 属于正常现象，它只是总控外壳，真正运行数据库实例的单元是 `postgresql@16-main.service`。

```bash
sudo ss -ltnp | grep 5432
```
```text
LISTEN 0      200        127.0.0.1:5432      0.0.0.0:*    users:(("postgres",pid=54618,fd=7))
LISTEN 0      200            [::1]:5432         [::]:*    users:(("postgres",pid=54618,fd=6))
```
- 默认仅监听 `127.0.0.1:5432` 和 `[::1]:5432`（本地回环），外网无法直接触达。
- `ls /etc/postgresql/` 输出 `16`：配置目录在 `/etc/postgresql/16/main/`，数据目录默认在 `/var/lib/postgresql/16/main/`。

---

## 2. 看懂核心配置文件

### ① `postgresql.conf`（管数据库自身运行参数）

```bash
sudo grep -nE "^listen_addresses|^port|^max_connections" /etc/postgresql/16/main/postgresql.conf
```
```text
64:port = 5432                          # (change requires restart)
65:max_connections = 100                        # (change requires restart)
```
- `port = 5432`：监听端口为 5432。
- `max_connections = 100`：最大并发连接数为 100。
- `# (change requires restart)`：修改这些参数光 `reload` 不生效，必须 `restart` 服务。
- `listen_addresses` 默认被 `#` 注释着，默认值为 `'localhost'`（只听本机回环）。

### ② `pg_hba.conf`（门禁规则表：谁能从哪用什么方式进来）

```bash
sudo grep -vE "^#|^$" /etc/postgresql/16/main/pg_hba.conf
```
```text
# 表头：连接方式(TYPE) | 目标库(DATABASE) | 数据库用户(USER) | 来源IP(ADDRESS) | 认证方式(METHOD)
local   all             postgres                                peer
local   all             all                                     peer
host    all             all             127.0.0.1/32            scram-sha-256
host    all             all             ::1/128                 scram-sha-256
local   replication     all                                     peer
host    replication     all             127.0.0.1/32            scram-sha-256
host    replication     all             ::1/128                 scram-sha-256
```
- **匹配顺序**：从上到下逐行匹配，命中第一条即生效。
- **`local`**：不走 TCP/IP 网络，走本机 **Unix Socket**（`/var/run/postgresql/.s.PGSQL.5432`），绕过传输层/网络层，直接通过 Linux 内核在本地进程间直连通信。
- **`peer`**：只在 `local` 下可用。内核核对**当前 Linux 用户名**是否与**要登录的数据库用户名（`-U` 指定）**在字符串上完全一致，相同才放行（与数据库 Owner 或 Linux 用户组无关）。
- **`host`**：走 TCP/IP 网络。`127.0.0.1/32` 和 `::1/128` 表示仅允许本机回环 IP（`/32` 精确匹配单个 IP），规则中没有任何公网 IP。外部流量由 Nginx 交给本机后端程序，再由后端以 `127.0.0.1` 连库（或管理员通过 SSH 隧道连入），绝不直接暴露给公网。
- **`scram-sha-256`**：要求提供密码，并使用现代安全哈希进行认证。
- 后 3 行 `replication` 用于主从复制同步，非普通业务库。

---

## 3. 创建独立业务用户与数据库（最小权限原则）

以系统用户 `postgres` 身份进入数据库终端（利用 `local ... peer` 免密）：

```bash
sudo -u postgres psql
```

在 `psql` 中执行（**注意 SQL 语句必须以分号 `;` 结尾**，否则提示符会变成 `-#` 等待继续输入）：

```sql
CREATE USER app_user WITH PASSWORD '<DEMO_PASS>';
CREATE DATABASE app_db OWNER app_user;
\du
\l
\q
```

- `\du`：列出所有数据库角色/用户及其权限属性：
  ```text
                               List of roles
   Role name |                         Attributes
  -----------+------------------------------------------------------------
   app_user  |
   postgres  | Superuser, Create role, Create DB, Replication, Bypass RLS
  ```
  可以看到 `app_user` 没有任何超级管理员属性，符合最小权限原则。
- `\l`：列出所有数据库及其 Owner、字符集与权限：
  ```text
                                                         List of databases
     Name    |  Owner   | Encoding | Locale Provider |   Collate   |    Ctype    | ...
  -----------+----------+----------+-----------------+-------------+-------------+-----
   app_db    | app_user | UTF8     | libc            | en_US.UTF-8 | en_US.UTF-8 | ...
   postgres  | postgres | UTF8     | libc            | en_US.UTF-8 | en_US.UTF-8 | ...
  ```
- `\q`：退出 `psql` 终端。

---

## 4. 连接测试与未授权拦截验证

### ① 本机合法连接（TCP + 密码认证）

```bash
psql -h 127.0.0.1 -U app_user -d app_db -c "SELECT current_user, current_database();"
```
- `-h` 指定主机地址，`-U` 指定数据库用户，`-d` 指定数据库名，`-c` 执行单条 SQL 后退出。
- 输入密码后成功返回：
  ```text
   current_user | current_database
  --------------+------------------
   app_user     | app_db
  (1 row)
  ```

### ② 本机错走 Unix Socket（`peer` 认证拦截）

```bash
psql -U app_user -d app_db
```
```text
psql: error: connection to server on socket "/var/run/postgresql/.s.PGSQL.5432" failed: FATAL:  Peer authentication failed for user "app_user"
```
- 不写 `-h` 默认走 `local` + `peer`，当前 Linux 用户名 `second` 与数据库用户名 `app_user` 不匹配，被直接拒绝。

### ③ 外部未授权来源直连 `5432`（被拦截）

在本地 WSL 直接探测 `<VPS_IP>:5432`：
- 若开启了 Clash TUN 模式，`nc -zv` 可能因本地 TUN 代答三次握手而误报 `succeeded!`；
- 关闭 TUN 后 `nc -zv -w 3 <VPS_IP> 5432` 超时，或直接用 Python 发送数据并等待回包验证真实连通性：

```bash
python3 -c "import socket; s=socket.create_connection(('<VPS_IP>',5432),3); s.sendall(b'x'); print(s.recv(16))"
```
```text
TimeoutError: timed out
```
确认外部未授权来源无法连接数据库。
