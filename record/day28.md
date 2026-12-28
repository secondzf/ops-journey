# Day 28 (2026-12-28) - 网络排障实战：网卡、路由、DNS、`nc` 与 `curl -v`（无代理 vs 有代理对照）

> 今日目标：建立“从底层到应用层”的网络排障心法，通过**无代理（纯直连）vs 有代理（TUN + Fake-IP）** A/B 对照实验，吃透 `ip a`、`ip route`、`dig`、`nc -zv` 与 `curl -vI` 的真实工作原理。
>
> **脱敏约定**：文中真实公网 IP 与本机全局 IPv6 后缀已替换为 `<VPS_IP>`、`<CLIENT_IP>` 等占位符。

---

## 一、排障工具准备
```bash
sudo apt update && sudo apt install -y dnsutils mtr-tiny netcat-openbsd tcpdump
```

---

## 二、无代理对照组（纯直连基准）

### 1. 网卡与路由（`ip -br a` / `ip route`）
```bash
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ ip -br a
lo               UNKNOWN        127.0.0.1/8 10.255.255.254/32 ::1/128
# 本地回环网卡，用于计算机内部通信（10.255.255.254 为 WSL2 本地 DNS 转发地址）
eth0             DOWN
# 未配置 WSL 的该接口，显示 DOWN 忽略即可
loopback0        UP
eth1             UP             10.168.130.0/16 2403:d400:<ipv6_1>/64 2403:d400:<ipv6_2>/128 fe80::<link_local>/64
# 校园网所在的真实出口网卡

(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ ip route
default via 10.168.0.1 dev eth1 proto kernel metric 35 onlink
# 默认出口走 10.168.0.1（校园网网关）
10.168.0.0/16 dev eth1 proto kernel scope link metric 291
# 访问校园网内网（10.168.x.x）直接走 eth1
10.168.0.1 dev eth1 proto kernel scope link metric 35
# 找校园网网关也是直接走 eth1 网卡
```

### 2. DNS 解析（`dig`）
```bash
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ dig github.com +short
20.6.7.17
# 解析 DNS，直接返回真实公网 IP

(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ dig @8.8.8.8 github.com
# 绕过默认 DNS，指定走 Google 的 8.8.8.8 DNS 服务器
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 55602
# status: NOERROR 表示无错误（域名不存在会报 NXDOMAIN）
;; QUESTION SECTION:
;github.com.                    IN      A
# 查询 github.com 的 A 记录（IPv4；AAAA 为 IPv6）

;; ANSWER SECTION:
github.com.             47      IN      A       20.247.166.64
# 返回 GitHub 真实 IPv4 20.247.166.64，TTL 47 秒
;; Query time: 179 msec
;; SERVER: 8.8.8.8#53(8.8.8.8) (UDP)
```

### 3. 端口连通性测试（`nc -zv`）
```bash
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ nc -zv -w 3 <VPS_IP> 22
Connection to <VPS_IP> 22 port [tcp/ssh] succeeded!
# 向服务器 22 端口发起 TCP 三次握手，22 端口开放因此连接成功

(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ nc -zv -w 3 <VPS_IP> 80
nc: connect to <VPS_IP> port 80 (tcp) timed out: Operation now in progress
# 防火墙仅放行 22 端口，80 端口被丢弃拦截，真实超时失败
```

### 4. 完整握手与 HTTP 链路（`curl -vI https://example.com`）
```text
# 1. 域名解析，直接用 IPv6 建立 TCP 连接
* Host example.com:443 was resolved.
* IPv6: 2606:4700:10::ac42:93f3, 2606:4700:10::6814:179a
* IPv4: 172.66.147.243, 104.20.23.154
*   Trying [2606:4700:10::ac42:93f3]:443...
* Connected to example.com (2606:4700:10::ac42:93f3) port 443

# 2. 核对安全证书，完成 TLS 1.3 加密握手
* TLSv1.3 (OUT), TLS handshake, Client hello (1):
* TLSv1.3 (IN), TLS handshake, Server hello (2):
* Server certificate:
*  subject: CN=example.com
*  expire date: Feb 22 23:53:08 2027 GMT
*  subjectAltName: host "example.com" matched cert's "example.com"
*  SSL certificate verify ok.

# 3. 发起 HTTP/2 请求并收到响应（> 为发出，< 为返回）
> HEAD / HTTP/2
> Host: example.com
< HTTP/2 200
< server: cloudflare
< cf-cache-status: HIT
< cf-ray: a7100e41dafa20e3-HKG
```

---

## 三、有代理实验组（TUN + Fake-IP + HTTP 代理对照）

### 1. 多出虚拟网卡 `eth2` 且默认路由优先级更高
```bash
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ ip -br a
lo               UNKNOWN        127.0.0.1/8 10.255.255.254/32 ::1/128
eth0             DOWN
loopback0        UP
eth1             UP             10.168.130.0/16 ...
eth2             UP             198.18.0.1/30 fdfe:dcba:9876::1/126   # 代理软件建立的 TUN 虚拟网卡

(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ ip route
default via 198.18.0.2 dev eth2 proto kernel metric 1 onlink   # metric=1 优先级高于 eth1(35)，公网流量优先进代理
default via 10.168.0.1 dev eth1 proto kernel metric 35 onlink
10.168.0.0/16 dev eth1 proto kernel scope link metric 291
198.18.0.0/30 dev eth2 proto kernel scope link metric 256
```

### 2. DNS 被代理拦截返回 Fake-IP
```bash
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ dig github.com +short
198.18.0.92

(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ dig @8.8.8.8 github.com
;; ANSWER SECTION:
github.com.             1       IN      A       198.18.0.92
;; Query time: 3 msec
;; SERVER: 8.8.8.8#53(8.8.8.8) (UDP)
```
* 即使显式指定 `@8.8.8.8`，TUN 模式仍接管了 UDP 53 流量，并在 `3 msec` 内返回了 `198.18.0.92`（Fake-IP，TTL=1s）。

### 3. `nc` 假阳性与 VPS 端实锤核验
```bash
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ nc -zv -w 3 <VPS_IP> 80
Connection to <VPS_IP> 80 port [tcp/http] succeeded!   # 假阳性！本地 TUN 代理先替目标回了 SYN-ACK
```
登录 `ssh my-vps` 实地核验，确认真实服务器只监听并放行了 `22` 端口：
```bash
second@racknerd-6a1dcd8:~$ sudo ss -ltnp && sudo ufw status
LISTEN      0      4096      0.0.0.0:22      0.0.0.0:*   users:(("sshd",...))
LISTEN      0      4096         [::]:22         [::]:*   users:(("sshd",...))
Status: active
OpenSSH                    ALLOW       Anywhere
```

### 4. `curl -vI` 经由本地 `7897` 代理隧道握手
```text
* Uses proxy env variable https_proxy == 'http://127.0.0.1:7897'
* Connected to 127.0.0.1 (127.0.0.1) port 7897
> CONNECT example.com:443 HTTP/1.1
< HTTP/1.1 200 Connection established
* SSL certificate verify ok.
> HEAD / HTTP/2
< HTTP/2 200
< cf-ray: a70fd9efca5e69e0-NRT   # 通过代理出口命中东京 NRT 节点（无代理时为香港 HKG）
```

---

## 四、核心对比总结与今日勘误

| 观测维度 | 无代理（纯直连） | 有代理（TUN + HTTP 代理） |
| :--- | :--- | :--- |
| **默认出口** | `eth1` → 校园网网关 `10.168.0.1` | `eth2` (`metric 1`) → `198.18.0.2` |
| **`dig github.com`** | 返回真实公网 IP（`20.6.7.17` 等） | 被拦截返回 Fake-IP（`198.18.0.92`，TTL=1） |
| **`nc -zv <VPS_IP> 80`** | `timed out`（真实被防火墙拦截） | **`succeeded!`（假阳性：本地代理抢答）** |
| **`curl -vI`** | 直连目标 IPv6（命中 `HKG`） | 先连 `127.0.0.1:7897` `CONNECT`（命中 `NRT`） |

* **小勘误**：敲成 `dig@8.8.8.8 github.com` 报 `command not found`，`dig` 与 `@8.8.8.8` 之间必须留空格；排查公网端口真实开放情况时，若本机开着 TUN 代理，务必加 `--noproxy '*'` 或从无代理机器（如 VPS）反测核验，避免被假阳性误导。


### 2. DNS 被代理拦截返回 Fake-IP
```bash
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ dig github.com +short
198.18.0.92

(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ dig @8.8.8.8 github.com
;; ANSWER SECTION:
github.com.             1       IN      A       198.18.0.92
;; Query time: 3 msec
;; SERVER: 8.8.8.8#53(8.8.8.8) (UDP)
```
* 即使显式指定 `@8.8.8.8`，TUN 模式仍接管了 UDP 53 流量，并在 `3 msec` 内返回了 `198.18.0.92`（Fake-IP，TTL=1s）。

### 3. `nc` 假阳性与 VPS 端实锤核验
```bash
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ nc -zv -w 3 <VPS_IP> 80
Connection to <VPS_IP> 80 port [tcp/http] succeeded!   # 假阳性！本地 TUN 代理先替目标回了 SYN-ACK
```
登录 `ssh my-vps` 实地核验，确认真实服务器只监听并放行了 `22` 端口：
```bash
second@racknerd-6a1dcd8:~$ sudo ss -ltnp && sudo ufw status
LISTEN      0      4096      0.0.0.0:22      0.0.0.0:*   users:(("sshd",...))
LISTEN      0      4096         [::]:22         [::]:*   users:(("sshd",...))
Status: active
OpenSSH                    ALLOW       Anywhere
```

### 4. `curl -vI` 经由本地 `7897` 代理隧道握手
```text
* Uses proxy env variable https_proxy == 'http://127.0.0.1:7897'
* Connected to 127.0.0.1 (127.0.0.1) port 7897
> CONNECT example.com:443 HTTP/1.1
< HTTP/1.1 200 Connection established
* SSL certificate verify ok.
> HEAD / HTTP/2
< HTTP/2 200
< cf-ray: a70fd9efca5e69e0-NRT   # 通过代理出口命中东京 NRT 节点（无代理时为香港 HKG）
```

---

## 四、核心对比总结与今日勘误

| 观测维度 | 无代理（纯直连） | 有代理（TUN + HTTP 代理） |
| :--- | :--- | :--- |
| **默认出口** | `eth1` → 校园网网关 `10.168.0.1` | `eth2` (`metric 1`) → `198.18.0.2` |
| **`dig github.com`** | 返回真实公网 IP（`20.6.7.17` 等） | 被拦截返回 Fake-IP（`198.18.0.92`，TTL=1） |
| **`nc -zv <VPS_IP> 80`** | `timed out`（真实被防火墙拦截） | **`succeeded!`（假阳性：本地代理抢答）** |
| **`curl -vI`** | 直连目标 IPv6（命中 `HKG`） | 先连 `127.0.0.1:7897` `CONNECT`（命中 `NRT`） |

* **小勘误**：敲成 `dig@8.8.8.8 github.com` 报 `command not found`，`dig` 与 `@8.8.8.8` 之间必须留空格；排查公网端口真实开放情况时，若本机开着 TUN 代理，务必加 `--noproxy '*'` 或从无代理机器（如 VPS）反测核验，避免被假阳性误导。