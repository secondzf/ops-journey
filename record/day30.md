# Day 30 (2026-12-30) - Nginx 部署、反向代理实战与 `502` 排障

> 今日目标：在 `my-vps` 上安装 Nginx 并开放 80 端口，配置反向代理将公网 `80` 请求转发至仅监听 `127.0.0.1:8000` 的后端进程，实操 `error.log` 定位 `502 Bad Gateway` 并在练手后关闭 80 端口。
>
> **脱敏约定**：真实服务器公网 IP 统一使用 `<VPS_IP>` 占位。

---

## 一、Nginx 环境安装与 80 端口验证

```bash
sudo apt update && sudo apt install -y nginx
sudo ufw allow 'Nginx HTTP'
# 打开 ufw 自带的 Nginx 应用规则，仅放行 80/tcp 端口
sudo ufw status
sudo ss -ltnp | grep :80
```

确认监听输出（`0.0.0.0:80` 与 `[::]:80`）：
```text
LISTEN 0      511          0.0.0.0:80        0.0.0.0:*    users:(("nginx",pid=27654,fd=5),("nginx",pid=27651,fd=5))
LISTEN 0      511             [::]:80           [::]:*    users:(("nginx",pid=27654,fd=6),("nginx",pid=27651,fd=6))
```

在本地 WSL2 绕开代理直连测试：
```bash
curl --noproxy '*' -I http://<VPS_IP>
# HTTP/1.1 200 OK
# Server: nginx/1.24.0 (Ubuntu)
```

---

## 二、反向代理配置（Nginx 80 → 后端 `127.0.0.1:8000`）

### 1. 启动仅限本地访问的模拟后端
```bash
mkdir -p /tmp/demo_backend
echo '<h1>Hello from 127.0.0.1:8000 behind Nginx! </h1>' > /tmp/demo_backend/index.html

python3 -m http.server 8000 --bind 127.0.0.1 --directory /tmp/demo_backend > /dev/null 2>&1 &
# --bind 127.0.0.1：仅绑定回环网卡，禁止外网直连 8000 端口
# --directory /tmp/demo_backend：指定该目录作为网站根目录（传目录而非 index.html 文件）

curl -s http://127.0.0.1:8000
# -s (--silent)：静默模式，隐藏下载进度条与统计表格，只输出响应正文
```

### 2. 编写 Nginx 站点配置并软链接启用
Ubuntu 的 Nginx 将配置分为 `sites-available/`（存放全部备用配置）与 `sites-enabled/`（存放软链接，决定实际启用哪些站点）：

```bash
sudo tee /etc/nginx/sites-available/demo.conf > /dev/null <<'EOF'
server {
    listen 80;
    # 监听 80 端口
    server_name _;
    # 服务名任意（匹配所有域名或直接 IP 访问）

    location / {
        proxy_pass http://127.0.0.1:8000;
        # 将外部请求转发到本机 127.0.0.1:8000 的后端进程
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        # 向后端传递真实 Host、客户端真实 IP 与完整转发链，避免后端日志全显示成 127.0.0.1
    }
}
EOF

sudo rm -f /etc/nginx/sites-enabled/default
# 删掉默认欢迎页软链接
sudo ln -s /etc/nginx/sites-available/demo.conf /etc/nginx/sites-enabled/demo.conf
# 用软链接启用 demo.conf
sudo nginx -t && sudo systemctl reload nginx
# 先做语法检查，通过后再平滑热重载
```

### 3. 本地验证与安全收尾
```bash
# 本地 WSL2 验证反向代理生效：
curl --noproxy '*' http://<VPS_IP>

# 练手结束后关闭 80 端口并清理临时后端（安全第一）：
sudo ufw delete allow 'Nginx HTTP'
sudo ufw status
pkill -f "http.server 8000" && rm -rf /tmp/demo_backend
```

---

## 三、今日排障与踩坑复盘

1. **SSH 期间切代理 / 重启代理内核导致终端假死**：
   * 保持 `ssh my-vps` 连接期间，若在本地来回开关 TUN 或重启代理内核，系统默认路由会在 `eth1` 与 `eth2` 之间突变，导致已建立的 SSH TCP 会话瞬间卡死无回显。
   * 应对：SSH 期间尽量保持代理状态稳定；卡死时按 **`回车` → `~` → `.`** 强制断开重连，并在 `~/.ssh/config` 配置 `ServerAliveInterval 15` / `ServerAliveCountMax 3`。
2. **`502 Bad Gateway` 真实排障定位（`8080` vs `8000`）**：
   * 本地 `curl` 返回 `HTTP/1.1 502 Bad Gateway`，在 VPS 核查 `ss -ltnp | grep 8000` 发现后端活着，查看 `/var/log/nginx/error.log` 看到 `upstream: "http://127.0.0.1:8080/"` 报错 `Connection refused`，立刻定位 `demo.conf` 里误写成了 `8080`，用 `sudo sed -i 's/8080/8000/'` 修复重载后恢复 `200`。
3. **Bash 双引号内 `!` 触发历史扩展**：
   * 执行 `echo "<h1>...Nginx!</h1>"` 报错 `-bash: !: event not found`，带感叹号的字符串应使用单引号 `'...'` 或在 `!` 后留空格。
4. **笔记命令笔误修正**：
   * `apt install -y Nginx` 应小写为 `nginx`；`--npproxy` 应为 `--noproxy`；`--directory` 需传目录 `/tmp/demo_backend`；`sites-abailable` 修正为 `sites-available`。


---

## 三、今日排障与踩坑复盘

1. **SSH 期间切代理 / 重启代理内核导致终端假死**：
   * 保持 `ssh my-vps` 连接期间，若在本地来回开关 TUN 或重启代理内核，系统默认路由会在 `eth1` 与 `eth2` 之间突变，导致已建立的 SSH TCP 会话瞬间卡死无回显。
   * 应对：SSH 期间尽量保持代理状态稳定；卡死时按 **`回车` → `~` → `.`** 强制断开重连，并在 `~/.ssh/config` 配置 `ServerAliveInterval 15` / `ServerAliveCountMax 3`。
2. **`502 Bad Gateway` 真实排障定位（`8080` vs `8000`）**：
   * 本地 `curl` 返回 `HTTP/1.1 502 Bad Gateway`，在 VPS 核查 `ss -ltnp | grep 8000` 发现后端活着，查看 `/var/log/nginx/error.log` 看到 `upstream: "http://127.0.0.1:8080/"` 报错 `Connection refused`，立刻定位 `demo.conf` 里误写成了 `8080`，用 `sudo sed -i 's/8080/8000/'` 修复重载后恢复 `200`。
3. **Bash 双引号内 `!` 触发历史扩展**：
   * 执行 `echo "<h1>...Nginx!</h1>"` 报错 `-bash: !: event not found`，带感叹号的字符串应使用单引号 `'...'` 或在 `!` 后留空格。
4. **笔记命令笔误修正**：
   * `apt install -y Nginx` 应小写为 `nginx`；`--npproxy` 应为 `--noproxy`；`--directory` 需传目录 `/tmp/demo_backend`；`sites-abailable` 修正为 `sites-available`。