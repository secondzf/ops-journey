# Day 25 (2026-12-25) - 云端部署实战：Ubuntu 24.04 VPS 初始化与 SSH 安全加固

> 今日目标：提前完成 W09 云服务器上云准备——拿到 RackNerd Ubuntu 24.04 VPS 后，完成系统摸底更新、非 `root` `sudo` 用户创建、SSH 公钥免密、`~/.ssh/config` 别名直连、`ufw` 防火墙、`sshd` 禁密码/禁 `root` 加固与 `fail2ban` 防爆破。
>
> **脱敏约定**：全文使用 `<ip>` / `<username>` 代替真实信息，真实公网 IP 与密钥仅保存在本地。

---

## 一、初次连接与系统摸底
拿到服务器 IP 和初始密码后，通过 `ssh root@<ip>` 进行初次连接并检查资源与端口情况：

```bash
cat /etc/os-release | grep PRETTY_NAME  # /etc/os-release 含多行发行版元数据，这里只抓取可读的系统全名 (Ubuntu 24.04 LTS)
free -m                                 # 检查内存与 Swap
df -Ph /                                # 检查根目录磁盘容量
ss -ltnp                                # 确认公网只监听了 22 (sshd) 端口
```

更新系统安全补丁（刚开机尚未加固时处于短暂裸奔窗口，等更新完立即进入加固）：
```bash
apt update && apt upgrade -y
```

---

## 二、创建日常非 `root` 用户
```bash
adduser <username>
usermod -aG sudo <username>
# -G 指定附加组 (sudo)；-a (--append) 表示“追加”而非覆盖！
# 若漏写 -a 只写 -G，会清空该用户原本所属的其他组，因此加组永远用 -aG
```
创建一个低权限日常账号，需要管理员权限时再通过 `sudo` 临时提权，避免长期直接用 `root` 操作或暴露 `root` 登录口。

---

## 三、本地配置 SSH 免密与别名直连
因为是从本地电脑连 VPS，下面操作在**本地终端**执行；同时**保留之前的 `root` SSH 窗口作为救生绳**，确认新通道完全可用前绝不关闭：

1. 检查本地公钥：`ls -la ~/.ssh`，若无则运行 `ssh-keygen -t ed25519 -C "ops-vps"` 生成。
2. 推送本地公钥到 VPS：
   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub <username>@<ip>
   ```
3. 在本地 `~/.ssh/config` 配置别名直连与心跳保活（权限必须为 `600`）：
   ```bash
   cat <<'EOF' >> ~/.ssh/config

   Host my-vps
       HostName <ip>
       User <username>
       IdentityFile ~/.ssh/id_ed25519
       ServerAliveInterval 60
       ServerAliveCountMax 3
   EOF
   chmod 600 ~/.ssh/config

   ssh my-vps    # 必须确认不输 SSH 密码即可直连
   sudo whoami   # 必须确认能提权返回 root
   ```
   * `ServerAliveInterval 60` / `ServerAliveCountMax 3`：每 60 秒发一次心跳包，防止长时间不操作被路由器/NAT 掐断连接（`client_loop: send disconnect: Broken pipe`）。

---

## 四、防火墙、禁用 `root`/密码登录与 `fail2ban`

```bash
# 1. 开启 ufw 防火墙（铁律：必须先 allow OpenSSH 放行 22 端口，再 enable！）
sudo ufw allow OpenSSH
sudo ufw enable
sudo ufw status

# 2. 禁用 root 登录与密码登录（在 sshd_config.d/ 下写 00- 开头的高优先级配置）
sudo tee /etc/ssh/sshd_config.d/00-hardening.conf > /dev/null <<'EOF'
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
EOF

sudo sshd -t && sudo systemctl restart ssh   # 先检查配置语法，无误再重启 ssh
sudo sshd -T | grep -E 'permitrootlogin|passwordauthentication'

# 3. 安装并启用 fail2ban（自动封禁多次密码/密钥爆破失败的外部 IP）
sudo apt install -y fail2ban
sudo systemctl enable --now fail2ban
sudo fail2ban-client status sshd
```

* **`ufw` 防火墙**：只放行 22 端口（后续部署 Nginx 再开放 80/443），其余所有入站端口默认拦截。
* **`00-hardening.conf` 为什么叫 `00-`**：OpenSSH 读取配置遵循**“先读到的先生效”**原则；Ubuntu 云镜像默认在 `50-cloud-init.conf` 等靠前文件里允许了密码登录，若写成 `99-hardening.conf` 会被顶掉，改名 `00-` 排到首位才能覆盖生效。
* **`sudo sshd -t`**：只做语法检查不重启服务，防止写错配置把 `ssh` 重启挂掉。
* **`fail2ban`**：实时监控 `sshd` 失败日志，刚启动即拦截到 4 次外部扫描尝试（`Total failed: 4`）。

---

## 五、最终验证与密码安全

在本地新开终端（并重启 VS Code 复测）：
```text
ssh my-vps       → 直接免密登录成功
ssh root@<ip>    → Permission denied (publickey).（成功拒绝）
```
* **独立强密码**：使用 `passwd` 将服务器日常用户的 `sudo` 密码替换为专属强密码，避免与常用账号密码撞库。

---

## 六、今日踩坑与复盘

1. **本地与远端终端混淆**：一度在 VPS 的 `root` 窗口里写入了 `~/.ssh/config`，且两端的 `id_ed25519.pub` 并非同一把钥匙；好在留意到 `ssh my-vps` 仍提示输密码，及时停手未锁死密码登录，回本地重推 WSL2 公钥后验证免密成功。
2. **`sshd -t` 救场**：写入 `PasswordAuthentication` 时多敲了一个空格变成 `Password Authentication`，`sudo sshd -t` 在重启前拦截报错，避免带病重启。
3. **`99-hardening.conf` 未生效**：实测 `ssh root@<ip>` 仍提示输密码，排查得知被靠前配置抢先匹配，用 `sudo mv` 改名为 `00-hardening.conf` 后立即生效。
4. **笔记笔误修正**：原笔记第 28 行 `~/ssh/` 漏了点（应为 `~/.ssh/`），已修正。
