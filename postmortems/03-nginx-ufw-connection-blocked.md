# Postmortem 03：HTTP 80 端口外部不可达（`ufw` 防火墙规则缺失）

- **日期**：2027-01-01
- **环境**：RackNerd VPS（Ubuntu 24.04）+ `ufw` + Nginx 1.24.0（监听 80 端口）
- **状态**：已恢复（故障注入演练；演练完成后按最小暴露原则再次关闭 80 端口）

---

## 1. 现象

从本地 WSL 访问 VPS 的 80 端口失败，服务端无正常响应：

```bash
curl --noproxy '*' --connect-timeout 5 -i http://<VPS_IP>
# curl: (52) Empty reply from server
```

*(注：不同网络环境下，防火墙丢包或拦截可能表现为连接超时 `Operation timed out` 或空回复 `Empty reply from server`。)*

---

## 2. 排查证据

1. **检查 Nginx 日志与后端 `demo_app` 日志**：
   - `/var/log/nginx/error.log` 停留在先前的旧记录，没有本次请求的新日志；
   - `sudo journalctl -u demo_app -n 5 --no-pager` 显示后端进程运行正常。
2. **使用控制变量法二分定位**：
   - 在 **VPS 本机**直接请求 `curl --noproxy '*' -i http://<VPS_IP>` → **返回 `HTTP/1.1 200 OK`**，说明 Nginx 与后端链路完全正常。
   - 在 **本地 WSL** 执行 `ping github.com` → 网络正常，排除 WSL 自身彻底断网。
   - 结论：问题锁定在 **外部流量入站到达 VPS 80 端口前的链路（防火墙/安全组）**。
3. **检查 VPS 防火墙 `ufw` 状态**，发现未放行 `80/tcp`：

```bash
sudo ufw status
```

```text
Status: active

To                         Action      From
--                         ------      ----
OpenSSH                    ALLOW       Anywhere
443/tcp                    ALLOW       Anywhere
OpenSSH (v6)               ALLOW       Anywhere (v6)
```

---

## 3. 根因

`ufw` 默认策略为拒绝入站（`deny incoming`），且规则列表中缺少 `80/tcp` 放行规则，导致外部发起的 HTTP 请求在到达 Nginx 进程之前即被防火墙拦截，因此 Nginx 日志无记录、VPS 本机测试却正常。

---

## 4. 修复与验证

临时放行 `80/tcp` 后，在本地 WSL 重新验证恢复 `200 OK`：

```bash
sudo ufw allow 80/tcp
```

```bash
curl --noproxy '*' --connect-timeout 5 -i http://<VPS_IP>
# HTTP/1.1 200 OK
```

演练结束确认无误后，按安全最小化原则关闭实验端口：

```bash
sudo ufw delete allow 80/tcp
```

---

## 5. 预防与固化

1. **排查顺序**：遇到“连接超时 / 空回复”且应用日志无记录时，优先用**本机 `curl` vs 外部 `curl`** 做二分隔离，再检查 `ss -lntp` 监听地址（是否仅绑定 `127.0.0.1`）与 `ufw status` / 云厂商安全组。
2. **变更留痕**：修改防火墙规则前先用 `sudo ufw status numbered` 确认现状，避免误删现网业务端口规则。
