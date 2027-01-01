# Postmortem 02：Nginx 403 Forbidden（静态目录缺少执行权限 `x`）

- **日期**：2027-01-01
- **环境**：RackNerd VPS（Ubuntu 24.04）+ Nginx 1.24.0（`location /static/` → `alias /opt/demo_static/`）
- **状态**：已恢复（故障注入演练）

---

## 1. 现象

访问 Nginx 静态资源路径 `/static/` 返回 `403 Forbidden`：

```bash
curl --noproxy '*' -i http://<VPS_IP>/static/
# HTTP/1.1 403 Forbidden
```

在 VPS 本机直接访问同样返回 `403 Forbidden`，排除客户端网络或外部防火墙问题，确认问题在 VPS 本机 Nginx 侧。

---

## 2. 排查证据

1. **查看 Nginx 错误日志**，明确指出对 `/opt/demo_static/index.html` 缺少权限（`13: Permission denied`）：

```bash
sudo tail -n 5 /var/log/nginx/error.log
```

```text
2027/01/01 11:16:27 [error] 48057#48057: *145 "/opt/demo_static/index.html" is forbidden (13: Permission denied), client: <CLIENT_IP>, server: _, request: "GET /static/ HTTP/1.1", host: "<VPS_IP>"
```

2. **对比验证目录权限**：
   - 将 `/opt/demo_static` 设为 `700`（`drwx------`）：返回 `403 Forbidden`。
   - 将 `/opt/demo_static` 设为 `744`（`drwxr--r--`，给 `other` 读权限 `r` 但无执行权限 `x`）：**仍然返回 `403 Forbidden`**。
   - 将 `/opt/demo_static` 设为 `755`（`drwxr-xr-x`，补上 `other` 的 `x` 权限）：立即返回 `200 OK`。

---

## 3. 根因

Nginx worker 进程默认以 `www-data` 用户运行，对 `root:root` 所有的 `/opt/demo_static` 属于 `other` 身份。

在 Linux 中，**目录的 `r` 与 `x` 权限含义不同于文件**：
- 目录的 `r`（4）仅允许列出目录内文件名；
- 目录的 `x`（1）才允许**进入 / 穿过目录**去访问其中的具体文件（如 `open("/opt/demo_static/index.html")`）。

因此目录权限为 `700` 或 `744` 时，`www-data` 无法穿过 `/opt/demo_static` 访问 `index.html`，内核返回 `13: Permission denied`，Nginx 返回 `403 Forbidden`。

---

## 4. 修复与验证

为静态资源目录授予标准 `755` 权限（保证父目录及当前目录对 Nginx 运行用户有 `x` 权限，文件本身保持 `644`）：

```bash
sudo chmod 755 /opt/demo_static
curl --noproxy '*' -i http://<VPS_IP>/static/
# HTTP/1.1 200 OK
# <h1>Static OK</h1>
```

---

## 5. 预防与固化

1. **权限规范**：静态网站目录统一使用 **目录 `755`、文件 `644`**，或将资源目录属主设为 Nginx 运行用户（`chown -R www-data:www-data`）。
2. **父目录检查**：排查 Nginx `403` 时，不仅看目标文件和末尾目录权限，还需确认从根目录向下的整条路径（如 `/opt` → `/opt/demo_static`）对 `www-data` 均有 `x` 权限，以及确认 `index` 默认文件是否存在。
