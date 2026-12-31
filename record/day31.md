# Day 31 (2026-12-31) - `systemd` 托管后端、`openssl` 证书与 Nginx HTTPS 全链路

> 今日目标：在 `my-vps` 上用 `systemd` 永久托管本地 `127.0.0.1:8000` 后端服务，使用 `openssl` 生成自签名 TLS 证书，在 Nginx 配置 **443 HTTPS + 80 自动 301 跳转**，并用 `curl -vk` 与 `openssl s_client` 完成全链路验证（约 Day 45 购入真实域名后再补 `certbot` 自动签发）。
>
> **脱敏约定**：真实服务器 IP 使用 `<VPS_IP>` 占位。

---

## 一、`systemd` 托管后端服务（`demo_app.service`）

使用 `systemd` 的 `Restart=always` 替代临时 `&` 后台进程，确保服务常驻与异常自愈：

```bash
sudo mkdir -p /opt/demo_app
echo '<h1>Hello HTTPS behind Nginx + systemd!</h1>' | sudo tee /opt/demo_app/index.html >/dev/null

# 配置文件必须放在 /etc/systemd/system/ 下，直接使用 sudo nano 编写多行配置
sudo nano /etc/systemd/system/demo_app.service
```

写入内容（注意键名区分大小写）：
```ini
[Unit]
Description=Demo Python Backend
After=network.target

[Service]
User=www-data
ExecStart=/usr/bin/python3 -m http.server 8000 --bind 127.0.0.1 --directory /opt/demo_app
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

重载配置、设置开机自启并确认绿灯 `active (running)`：
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now demo_app
sudo systemctl status demo_app --no-pager
```

---

## 二、`openssl` 生成自签名 TLS 证书

```bash
sudo mkdir -p /etc/nginx/ssl
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /etc/nginx/ssl/demo.key \
  -out /etc/nginx/ssl/demo.crt \
  -subj "/CN=demo.local"
```
* 生成两份文件：**公钥证书 `.crt`**（发给客户端验明身份）与 **私钥 `.key`**（服务器严格保密，用于解密/签名）。

---

## 三、配置 Nginx HTTPS（443 + 80 自动 301 跳转）

使用 `sudo nano /etc/nginx/sites-available/demo.conf` 编辑配置（**每条指令末尾必须带分号 `;`**）：

```nginx
server {
    listen 80;
    server_name _;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    server_name _;

    ssl_certificate     /etc/nginx/ssl/demo.crt;
    ssl_certificate_key /etc/nginx/ssl/demo.key;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```
* 上半段 `listen 80`：任何 HTTP 请求直接 `301` 重定向到 `https://`。
* 下半段 `listen 443 ssl`：加载 `.crt` 与 `.key` 完成 TLS 解密，再转发给 `systemd` 托管的 `127.0.0.1:8000`。

放行 `Nginx Full`（80+443）、检查语法并重载，随后在本地 WSL2 验证并清理公网端口：
```bash
# VPS 端：
sudo ufw allow 'Nginx Full'
sudo nginx -t && sudo systemctl reload nginx

# 本地 WSL2 端验证：
curl --noproxy '*' -I http://<VPS_IP>                                       # 验证 301 Moved Permanently -> https://
curl --noproxy '*' -vk https://<VPS_IP>                                      # 验证 HTTPS 内容（-k 跳过自签名信任校验）
openssl s_client -connect <VPS_IP>:443 </dev/null 2>/dev/null | head -n 20   # 查看 TLS 握手与证书信息

# 练手结束后在 VPS 端关闭 80/443，恢复仅开放 22 端口：
sudo ufw delete allow 'Nginx Full'
sudo ufw status
```

---

## 四、今日实操与默写勘误复盘

1. **多行配置编辑工具切换**：命令行翻找多行 `tee <<'EOF'` 容易导致终端光标错位；改用 **`sudo nano 文件路径`** 直接编辑保存（`Ctrl+O` → 回车 → `Ctrl+X`），无需提前 `sudo touch`。
2. **实操拼写排障**：
   * `/etc/systemed/...`（多 `e`）、`-- bind`（多空格导致 `python3` 报 `status=2` 不断 `auto-restart`）、`mutil-user.target`（应为 `multi-user.target`，需先 `disable` 再改）、`openssl -x590`（应为 `-x509`）、`openssl s-client`（应为 `s_client`）。
3. **笔记凭记忆默写时的 7 处细节修正**：
   * `mkdir -p /opt/demo_app` 需加 `sudo`；
   * `demo_app.service` 路径误写为 `/opt/demo_app/demo_app.service`，应为 `/etc/systemd/system/demo_app.service`；
   * `After=user.target` → `After=network.target`；
   * `user=www-data`（`systemd` 区分大小写，应为 `User=www-data`）、`RestarsSec` → `RestartSec`、`damo_app` → `demo_app`、`demo.loacl` → `demo.local`；
   * Nginx `demo.conf` 内 `ssl_certificate`、`proxy_pass`、`proxy_set_header` 等行末尾漏了分号 `;`（已补齐）。
