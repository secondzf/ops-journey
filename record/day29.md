# Day 29 (2026-12-29) - `mtr` 链路追踪、`tcpdump` 抓包实战与服务监听排查

> 今日目标：掌握 `mtr` 丢包定位、用 `sudo tcpdump` 亲眼观测“防火墙静默丢弃”与“完整 TCP 三次握手/挥手”、区分 `TIME_WAIT` 与 `CLOSE_WAIT`，并通过本地 `127.0.0.1` vs `0.0.0.0` 监听盲盒完成一次真实排障。
>
> **脱敏约定**：文中真实服务器与客户端公网 IP 已替换为 `<VPS_IP>`、`<CLIENT_IP>`。

---

## 一、`mtr` 全链路路由与丢包追踪

```bash
# 1. 有代理（TUN 模式）时，流量被本地代理接管，只能看到 1 跳：
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ mtr -r -c 5 <VPS_IP>
  1.|-- <VPS_IP>                   0.0%     5  248.5 268.5 223.9 296.6  31.5

# 2. 关闭代理后，完整 23 跳公网物理路径：
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ mtr -r -c 5 <VPS_IP>
Start: 2026-12-29T15:20:04+0800
HOST: DESKTOP-I6EEPPQ             Loss%   Snt   Last   Avg  Best  Wrst StDev
  1.|-- 10.168.0.1                 0.0%     5   12.9  13.9   6.9  24.5   6.4
  2.|-- ???                       100.0     5    0.0   0.0   0.0   0.0   0.0
  ...
  9.|-- 58.247.64.114              0.0%     5    4.7   5.8   4.3  11.0   2.9
 14.|-- 219.158.9.90              20.0%     5   27.4  27.0  26.6  27.4   0.4
 15.|-- 219.158.4.10               0.0%     5  174.7 175.0 174.7 175.3   0.2
 17.|-- be3360.ccr42.lax01.atlas.  0.0%     5  287.0 282.8 266.6 292.0  10.3
 ...
 23.|-- <VPS_IP>                  20.0%     5  281.4 266.9 250.0 281.4  14.2
```

* `mtr` 结合了路由追踪与丢包/延迟统计；`-r` 输出汇总报表，`-c 5` 表示每个节点发送 5 个探测包。
* **判读要点**：中间跳显示 `???` 或部分丢包，通常是路由器对 ICMP 限速或不回复，只要终点跳正常到达且不连续丢包即可；只有从某一跳开始**直到终点都持续丢包**，才说明那一段链路真有问题。

---

## 二、`sudo tcpdump` 抓包实战

### 1. VPS 端抓包：防火墙静默丢弃（有去无回 → `timed out`）
```bash
# 本地终端 1（无代理）：
$ nc -zv -w 3 <VPS_IP> 80
nc: connect to <VPS_IP> port 80 (tcp) timed out: Operation now in progress

# VPS 终端 2：
second@racknerd-6a1dcd8:~$ sudo tcpdump -i any port 80 -nn -c 3
07:28:55.379410 eth0  In  IP <CLIENT_IP>.21930 > <VPS_IP>.80: Flags [S], seq 602569592, ...
07:28:56.427074 eth0  In  IP <CLIENT_IP>.21930 > <VPS_IP>.80: Flags [S], seq 602569592, ...
07:28:57.441283 eth0  In  IP <CLIENT_IP>.21930 > <VPS_IP>.80: Flags [S], seq 602569592, ...
3 packets captured
```
* `-i any` 监测所有网卡，`port 80` 只抓 80 端口（**防抓 22 端口导致 SSH 自己无限刷屏**），`-nn` 不反解域名与端口名，`-c 3` 抓满 3 个包自动退出。
* **`Flags [S]`**：TCP 三次握手的第 1 步 `SYN` 请求包。由于 VPS 防火墙（`ufw`）静默拦截了 80 端口，服务器**没有任何回包**（区别于服务未开时的 `RST` 秒拒），客户端每隔 1 秒触发一次超时重传，最终在 3 秒后报 `timed out`。

### 2. 本地 `loopback0` 抓包：完整 TCP 三次握手与四次挥手
```bash
# 终端 1：启动临时 HTTP 服务
python3 -m http.server 18080

# 终端 2：先挂上 tcpdump 监听（WSL2 镜像模式本地回环流量会经过 loopback0，用 -i any 避免漏抓）
sudo tcpdump -i any port 18080 -nn -c 14

# 终端 3：发起端口连接测试
nc -zv -w 3 127.0.0.1 18080
# Connection to 127.0.0.1 18080 port [tcp/*] succeeded!
```
抓包关键帧对齐解读（`127.0.0.1.46668` → `127.0.0.1.18080`）：
```text
# 1. 第一次握手（[S] = SYN）：客户端请求建立连接
16:09:40.368544 loopback0 In  IP 127.0.0.1.46668 > 127.0.0.1.18080: Flags [S], seq 642273547, ...

# 2. 第二次握手（[S.] = SYN-ACK，"." 表示 ACK）：服务端应答，ack = 642273547 + 1
16:09:40.368651 loopback0 Out IP 127.0.0.1.18080 > 127.0.0.1.46668: Flags [S.], seq 3182588256, ack 642273548, ...

# 3. 第三次握手（[.] = ACK）：客户端确认，连接正式建立
16:09:40.368796 loopback0 Out IP 127.0.0.1.46668 > 127.0.0.1.18080: Flags [.], ack 1, ...

# 4. 挥手断连（[F.] = FIN-ACK）：nc -z 测试完毕后主动断开连接
16:09:40.368861 loopback0 Out IP 127.0.0.1.46668 > 127.0.0.1.18080: Flags [F.], seq 1, ack 1, ...
16:09:40.369666 loopback0 Out IP 127.0.0.1.18080 > 127.0.0.1.46668: Flags [F.], seq 1, ack 2, ...
16:09:40.369764 loopback0 Out IP 127.0.0.1.46668 > 127.0.0.1.18080: Flags [.], ack 2, ...
```

---

## 三、故障盲盒实战：`127.0.0.1` vs `0.0.0.0` 监听地址排查

```bash
(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ python3 -m http.server 18081 --bind 127.0.0.1 >/dev/null 2>&1 &
[1] 38785

(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ nc -zv -w 2 127.0.0.1 18081
Connection to 127.0.0.1 18081 port [tcp/*] succeeded!

(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ nc -zv -w 2 10.168.130.0 18081
nc: connect to 10.168.130.0 port 18081 (tcp) failed: Connection refused

(.venv) second@DESKTOP-I6EEPPQ:~/ops-journey$ ss -lntp | grep "18081"
LISTEN 0      5           127.0.0.1:18081      0.0.0.0:*    users:(("python3",pid=38785,fd=3))
```
* **破案结论**：`ss -lntp` 第 4 列显示该服务只绑定在 **`127.0.0.1:18081`**（仅限本机回环网卡访问），未绑定在 **`0.0.0.0:18081`**（全网卡监听），因此同机局域网 IP `10.168.130.0` 访问时直接被内核秒拒 `Connection refused`。
* 测试结束后使用 `pkill -f "http.server 18081"` 清理后台进程。

---

## 四、TCP 高频状态速查（`ss -ant`）
* **`ESTAB`（`ESTABLISHED`）**：正在正常收发数据的活跃连接。
* **`TIME-WAIT`（`TIME_WAIT`）**：主动断连方的正常冷却收尾状态（高并发短连接时常见，属正常机制）。
* **`CLOSE-WAIT`（`CLOSE_WAIT`）**：**代码泄漏警报**——对端已发 `FIN` 挂断，但本地程序未调用 `.close()` 释放 socket，数量持续堆积会耗尽文件描述符（`fd`）。

本机实测 `ss -ant`（可清晰看到 `LISTEN`、`ESTAB` 与 `TIME-WAIT` 状态）：

```bash
State        Recv-Q    Send-Q        Local Address:Port        Peer Address:Port    Process   
LISTEN       0         511               127.0.0.1:44763            0.0.0.0:*                 
LISTEN       0         4096             127.0.0.54:53               0.0.0.0:*                 
LISTEN       0         511               127.0.0.1:16901            0.0.0.0:*                 
LISTEN       0         511               127.0.0.1:45907            0.0.0.0:*                 
LISTEN       0         4096          127.0.0.53%lo:53               0.0.0.0:*                 
LISTEN       0         1000         10.255.255.254:53               0.0.0.0:*                 
LISTEN       0         511               127.0.0.1:46203            0.0.0.0:*                 
LISTEN       0         4096              127.0.0.1:46357            0.0.0.0:*                 
ESTAB        0         0                198.18.0.1:47918        198.18.0.16:443               
ESTAB        0         0                 127.0.0.1:44644          127.0.0.1:44763             
ESTAB        0         0                 127.0.0.1:44652          127.0.0.1:44763             
TIME-WAIT    0         0                 127.0.0.1:46357          127.0.0.1:46506             
TIME-WAIT    0         0                 127.0.0.1:46357          127.0.0.1:45352             
ESTAB        0         0                 127.0.0.1:46357          127.0.0.1:57427             
ESTAB        0         0                 127.0.0.1:46357          127.0.0.1:55390             
ESTAB        0         0                 127.0.0.1:16901          127.0.0.1:48260             
ESTAB        0         0                 127.0.0.1:44763          127.0.0.1:44652             
ESTAB        0         0                 127.0.0.1:48260          127.0.0.1:16901             
ESTAB        0         0                 127.0.0.1:46357          127.0.0.1:50690             
ESTAB        0         0                 127.0.0.1:46357          127.0.0.1:50527             
ESTAB        0         0                 127.0.0.1:44763          127.0.0.1:44644             
ESTAB        0         0                198.18.0.1:46422        198.18.0.35:443               
ESTAB        0         0                198.18.0.1:45018        198.18.0.24:443               
ESTAB        0         0                198.18.0.1:47264        198.18.0.43:443               
ESTAB        0         0                198.18.0.1:44630        198.18.0.16:443               
TIME-WAIT    0         0                 127.0.0.1:46357          127.0.0.1:46688             
TIME-WAIT    0         0                 127.0.0.1:46357          127.0.0.1:46558  
```

```