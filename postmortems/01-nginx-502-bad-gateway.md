# Postmortem 01：Nginx 502 Bad Gateway（后端服务停止）

- **日期**：2027-01-01
- **环境**：RackNerd VPS（Ubuntu 24.04）+ Nginx 1.24.0 + `demo_app.service`（Python `http.server` 监听 `127.0.0.1:8000`）
- **状态**：已恢复（故障注入演练）

---

## 1. 现象

外部客户端请求 Nginx 80 端口反代入口返回 `502 Bad Gateway`：

```bash
curl --noproxy '*' -i http://<VPS_IP>
# HTTP/1.1 502 Bad Gateway
```

---

## 2. 排查证据

1. **查看 Nginx 错误日志**，确认 Nginx 自身存活，但连接上游 `127.0.0.1:8000` 被拒绝：

```bash
sudo tail -n 5 /var/log/nginx/error.log
```

```text
2027/01/01 10:58:53 [error] 45942#45942: *138 connect() failed (111: Connection refused) while connecting to upstream, client: <CLIENT_IP>, server: _, request: "GET / HTTP/1.1", upstream: "http://127.0.0.1:8000/", host: "<VPS_IP>"
```

2. **检查 `8000` 端口监听状态**，无任何输出，确认没有任何进程在监听 `8000`：

```bash
sudo ss -lntp | grep 8000
```

3. **检查后端 `systemd` 服务状态**，确认服务已停止（`inactive (dead)`）：

```bash
sudo systemctl status demo_app --no-pager -n 5
```

```text
○ demo_app.service - Demo Python Backend
     Loaded: loaded (/etc/systemd/system/demo_app.service; enabled; preset: enabled)
     Active: inactive (dead) since Fri 2027-01-01 10:58:38 UTC; 2min 21s ago
```

---

## 3. 根因

后端服务 `demo_app.service` 处于停止状态（`127.0.0.1:8000` 无监听进程）。Nginx 收到外部请求并尝试转发给 `upstream` 时，内核直接返回 `111: Connection refused`，Nginx 遂向客户端返回 `502 Bad Gateway`。

> 注：同样报 `connect() failed (111: Connection refused)` 的另一种常见根因是 Nginx `proxy_pass` 端口配置错误（例如指向 `8080` 而后端实际在 `8000`）。

---

## 4. 修复与验证

拉起后端服务并确认端口恢复监听：

```bash
sudo systemctl start demo_app && sudo ss -lntp | grep 8000
```

从本地 WSL 重新发起请求，恢复 `HTTP/1.1 200 OK`：

```bash
curl --noproxy '*' -i http://<VPS_IP>
```

---

## 5. 预防与固化

1. **进程自愈**：在 `systemd` unit 中保留 `Restart=always` 与 `RestartSec=3`，防止进程异常退出后长期无人值守。
2. **变更校验**：修改 Nginx `proxy_pass` 后用 `sudo nginx -t` + `ss -lntp` 核对配置端口与实际监听端口一致。
3. **监控告警**：后续接入 HTTP 探活脚本，连续出现非 `2xx/3xx`（如 `502`）时自动触发告警。
