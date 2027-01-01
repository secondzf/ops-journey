# Day 32 — Nginx 故障注入盲排与复盘（W11）

今日按 [WEEKLY_PLAN.md](../WEEKLY_PLAN.md) 的 **W11（Nginx 故障注入盲排与复盘）**，在不影响 443 端口现有服务的前提下，在 VPS **80 端口**完成了 3 类经典线上故障的注入、盲排与恢复，并沉淀为 `postmortems/` 下的 3 篇标准故障复盘：

- [01-nginx-502-bad-gateway.md](../postmortems/01-nginx-502-bad-gateway.md)
- [02-nginx-403-forbidden.md](../postmortems/02-nginx-403-forbidden.md)
- [03-nginx-ufw-connection-blocked.md](../postmortems/03-nginx-ufw-connection-blocked.md)

---

## 1. 故障 1：502 Bad Gateway（后端进程挂掉）

- **注入**：`sudo systemctl stop demo_app`
- **现象**：WSL 执行 `curl --noproxy '*' -i http://<VPS_IP>` 返回 `502 Bad Gateway`。
- **排查过程**：
  1. 看 Nginx 错误日志 `sudo tail -n 5 /var/log/nginx/error.log`：
     ```text
     2027/01/01 10:58:53 [error] 45942#45942: *138 connect() failed (111: Connection refused) while connecting to upstream, client: <CLIENT_IP>, server: _, request: "GET / HTTP/1.1", upstream: "http://127.0.0.1:8000/", host: "<VPS_IP>"
     ```
     `connect() failed (111: Connection refused)` 是经典报错（Day 30 `proxy_pass` 写错端口时也见过），说明 Nginx 去连 `127.0.0.1:8000` 找不到监听进程。
  2. `sudo ss -lntp | grep 8000` 无输出，证实 8000 端口确实无人监听。
  3. `sudo systemctl status demo_app --no-pager -n 5` 显示 `Active: inactive (dead)`，确认后端服务已停止。
- **修复与验证**：
  ```bash
  sudo systemctl start demo_app && sudo ss -lntp | grep 8000
  curl --noproxy '*' -i http://<VPS_IP>   # 200 OK
  ```

---

## 2. 故障 2：403 Forbidden（目录权限缺少 `x`）

- **注入**：创建 `/opt/demo_static/index.html`，将 `/opt/demo_static` 权限设为 `700`，在 `/etc/nginx/sites-available/demo.conf` 增加：
  ```nginx
  location /static/ {
      alias /opt/demo_static/;
  }
  ```
  执行 `sudo nginx -t && sudo systemctl reload nginx`。
- **现象**：访问 `http://<VPS_IP>/static/` 返回 `403 Forbidden`。
- **排查过程**：
  1. 看 Nginx 错误日志：
     ```text
     2027/01/01 11:16:27 [error] 48057#48057: *145 "/opt/demo_static/index.html" is forbidden (13: Permission denied), client: <CLIENT_IP>, server: _, request: "GET /static/ HTTP/1.1", host: "<VPS_IP>"
     ```
  2. 在 VPS 本机 `curl --noproxy '*' -i http://<VPS_IP>/static/` 同样返回 `403`，且 `ss -lntp | grep 8000`、`systemctl status demo_app` 均正常，排除网络与后端问题，锁定本机文件/目录权限问题。
  3. **关键验证**：将 `/opt/demo_static` 改为 `744`（给了 `other` 读权限 `r`）**依然报 `403`**；改成 `755` 后立刻恢复 `200 OK`。
- **核心收获（文件 vs 目录权限差异）**：
  - 对**文件**：`r` 表示读内容。
  - 对**目录**：`r` 只能列出目录里的文件名；**`x`（执行/进入权限）才允许穿过目录去打开里面的文件**。Nginx worker 默认以 `www-data` 运行，必须对静态目录拥有 `x` 权限才能访问 `index.html`。
  - 静态资源标准权限：**目录 `755`，文件 `644`**。

---

## 3. 故障 3：外部无法访问（`ufw` 误封 80 端口）

- **注入**：`sudo ufw delete allow 80/tcp`
- **现象**：WSL 执行 `curl --noproxy '*' --connect-timeout 5 -i http://<VPS_IP>` 报错：
  ```text
  curl: (52) Empty reply from server
  ```
- **排查过程（控制变量二分定位）**：
  1. 检查 Nginx `error.log` 和 `sudo journalctl -u demo_app -n 5 --no-pager`：没有任何新增报错，后端完全正常。
  2. 在 **VPS 本机** 执行 `curl --noproxy '*' -i http://<VPS_IP>` → **正常返回 `200 OK`**。
  3. 在 **WSL** 执行 `ping github.com` → 外网通畅。
  4. 由此锁定问题出在“WSL 到 VPS 80 端口的入站链路”。检查 `sudo ufw status`，发现确实缺少 `80/tcp` 放行规则。
- **修复与收口**：
  ```bash
  sudo ufw allow 80/tcp
  # WSL 验证返回 HTTP/1.1 200 OK 后，按安全最小化原则关闭实验端口：
  sudo ufw delete allow 80/tcp
  ```

---

## 今日排障速记

| 现象 | 第一眼排查方向 | 关键证据 |
| :--- | :--- | :--- |
| `502 Bad Gateway` | Nginx `error.log` → `ss -lntp` → `systemctl status` | `111: Connection refused`（后端挂了或端口写错） |
| `403 Forbidden` | Nginx `error.log` → 运行用户与目录整条路径权限 | `13: Permission denied`（目录缺 `x` 权限或无默认页） |
| 超时 / 空回复且无应用日志 | 本机 `curl` vs 外部 `curl` → `ss -lntp` 监听地址 → `ufw status` / 安全组 | 本机通、外部不通，防火墙未放行 |

---

## 4. 顺手解决：`git push`（SSH）走本地代理不卡顿

- **现象**：代理对 `github.com` 测速正常，但 `git pull --rebase && git push` 与 `ssh -T git@github.com` 均卡死。
- **原因**：测速/网页走的是 HTTP 代理端口（`127.0.0.1:7897`），而 `ssh` 默认不读取 `http_proxy` 环境变量，直接裸连或命中 Fake-IP 导致握手卡住。
- **验证与解决**：在 `~/.ssh/config` 为 `github.com` 指定走 `ssh.github.com:443` 并通过 `nc -X connect` 经本地代理转发：
  ```sshconfig
  Host github.com
      Hostname ssh.github.com
      Port 443
      User git
      ProxyCommand nc -X connect -x 127.0.0.1:7897 %h %p
  ```
  随后 `ssh -T git@github.com` 与 `git pull --rebase && git push` 恢复秒连。

