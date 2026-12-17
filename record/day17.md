# Day 17 (2026-12-17) - Bash 实战巩固：健康检查升级与日志归档清理

> 今日目标：用两个带参数校验、函数封装、`set -euo pipefail` 与 `shellcheck` 检查的实战脚本收尾 W04 Bash 阶段（对应脚本：[health_check.sh](../scripts/health_check.sh)、[cleanup_logs.sh](../scripts/cleanup_logs.sh)）。

---

## 一、系统健康检查脚本（`scripts/health_check.sh`）

### 1. 参数默认值与指标采集
```bash
#!/bin/bash
set -euo pipefail

min_mem_mb="${1:-1024}"
max_disk_pct="${2:-80}"
avail_mb="$(free -m | awk '/^Mem:/ {print $7}')"
# free -m 以 MB 为单位输出，avail_mb 也可以用 $NF 取最后一列 available
disk_pct="$(df -P -h / | awk 'NR==2 {print $(NF-1)}' | tr -d '%')"
```

* **`df -P -h /` 的设计思路**：
  * `df` 后面可以直接跟路径（如 `/`），只输出根目录所在分区的占用情况，避免写死 `/dev/sdd` 导致换机器（如云服务器 `/dev/vda1` 或容器环境）后失效。
  * **`-P`（POSIX 模式）**：强制单行输出，防止设备名过长折行或第一列为空时 `$5` 取错列。
  * **`NR==2 {print $(NF-1)}`**：只取第 2 行（跳过表头）的倒数第 2 列（`Use%`），再用 `tr -d '%'`（或 `sed 's/%//'`）去掉百分号。

### 2. 函数封装与验证输出
```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ ./scripts/health_check.sh 99999 0
=== System Health Report (2026-12-17 20:13:35) ===
Uptime: up 1 hour, 14 minutes
Available Memory: 6076 MB
Disk Usage (/): 1%
[WARN] Available memory is below 99999 MB.
[WARN] Disk usage is above 0%.
```

---

## 二、日志归档与清理脚本（`scripts/cleanup_logs.sh`）

### 1. 目录检查与临时资源自动善后（`mktemp` + `trap`）
* 目录校验：`if ! [[ -d "${target_dir}" ]]; then`
* 临时文件与兜底清理：
  ```bash
  tmp_list=$(mktemp)            # 创建临时文件并将路径存在变量里面
  trap 'rm -f "$tmp_list"' EXIT # 注册退出钩子，类似 try...finally
  ```
  * **`trap '命令' 事件`**：无论脚本是正常结束、`exit 1` 报错退出、还是 `set -e` 中途退出或 `Ctrl+C`（`INT`），只要进程准备退出就会触发 `EXIT`，自动清理临时文件。
  * **为什么外层用单引号 `'...'`**：让 Bash 原封不动记住这句命令，**等到真正触发退出时**再去展开 `"$tmp_list"`（用双引号会在注册时就提前展开，易受 `shellcheck` SC2064 警告）。
  * **放置位置**：必须紧跟在 `mktemp` 创建资源之后立刻写 `trap`，防止中间某行提前报错时钩子还没挂上。
  * **补充信号**：常见还有 `INT`（`Ctrl+C`）、`TERM`（`kill -15` 请求体面退出）；但 **`kill -9`（`SIGKILL`）是内核直接强杀，不会触发 `trap`**，因此运维中不到卡死不直接 `kill -9`。

### 2. 查找、判空、打包与批量删除
```bash
find "${target_dir}" -maxdepth 1 -type f -name "*.log" -mtime +"${days}" > "${tmp_list}"

if ! [[ -s "${tmp_list}" ]]; then
    echo "No logs older than ${days} days."
    exit 0
fi

mkdir -p "${target_dir}/archive"
tar -czvf "${target_dir}/archive/logs_$(date '+%Y%m%d_%H%M%S').tar.gz" -T "${tmp_list}" && xargs -a "${tmp_list}" rm -f
```

* **`find ... -maxdepth 1`**：`-maxdepth 1` 是全局选项，必须写在 `-type` / `-name` / `-mtime` 等条件之前。
* **`[[ -s "${tmp_list}" ]]`**：判断文件存在且**非空**；为空则说明没有过期日志，直接友好退出。
* **`tar ... -T "${tmp_list}"`**：
  * 压缩包路径写成 `"${target_dir}/archive/logs_$(date '+%Y%m%d_%H%M%S').tar.gz"`，最终文件名就是 `logs_年月日_时分秒.tar.gz`。
  * `-T` 表示从指定文件列表读取要打包的文件路径。
  * 运行时出现 `tar: Removing leading '/' from member names` 属于**正常安全提示**（剥离绝对路径开头的 `/` 防止解压覆盖根目录），并非报错。
* **`xargs -a "${tmp_list}" rm -f`**：
  * `xargs` 负责把文本行转换成命令行参数，喂给不接收标准输入的命令（如 `rm`）。
  * `-a` 直接指定从文件读参数（省去 `cat ... | xargs`），且自带分批防爆机制（几万个文件也不会触发 `Argument list too long`）。
  * *进阶避坑*：默认 `xargs` 按空格和换行切分，若文件名含空格，需用 `xargs -d '\n'` 或 `find ... -print0 | xargs -0`。

---

## 三、今日勘误与纠错

1. **Bash 函数返回值与变量作用域误区**：
   * 最初尝试用 `r_mem="check_memory"` 接收函数返回值——加上双引号只是把字符串 `"check_memory"` 赋给了变量；即便不加引号，Bash 也不像 Python/C++ 那样用 `return` 直接传值给变量（`return` 只返回 `0–255` 的退出状态码 `$?`）。
   * Bash 中函数内**不加 `local` 的变量默认就是全局变量**（不需要写也不存在 `global` 关键字），因此可以通过全局变量 `status=1` 汇总状态，或者直接用 `if check_memory; then ...` 接收函数状态。
2. **`$(date ...)` 与单引号闭合顺序写反（`unexpected EOF`）**：
   * 在 `cleanup_logs.sh` 第 23 行修改多余括号时，写成了 `$(date '+%Y%m%d_%H%M%S)'.tar.gz`，把闭合 `$(...)` 的右括号 `)` 关进了单引号 `'` 里，导致 `$(` 没闭合、脚本报 `unexpected EOF while looking for matching "`。
   * 正确写法是先用 `'` 闭合 `date` 格式串，再用 `)` 闭合命令替换：`$(date '+%Y%m%d_%H%M%S')`。
3. **`find` 全局选项位置警告**：
   * 最初将 `-maxdepth 1` 放在 `-mtime +"${days}"` 后面，触发 `find: warning: you have specified the global option -maxdepth after the argument -mtime`。全局选项必须紧跟路径之后、放在过滤条件前面。
4. **`df` 与 `awk` 笔记复现笔误**：
   * 笔记中最初复现为 `df -Ph / | awk '{print $(NF-1)'} | tr -d "%"`：一处是漏了 `NR==2`（会连表头 `Use%` 一起输出），另一处是 `awk` 闭合单引号 `'` 写在了 `}` 里面（应为 `awk 'NR==2 {print $(NF-1)}'`）。
5. **脚本文件命名与目录规范**：
   * 清理了旧的连字符脚本 `scripts/health-check.sh`，统一采用下划线命名 `scripts/health_check.sh`，`scripts/` 下全部脚本均已通过 `shellcheck` 0 警告检查。