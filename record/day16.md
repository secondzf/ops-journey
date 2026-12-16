# day16

> 本日内容：W04 工程化脚本 ① —— Nginx 日志统计脚本（`scripts/analyze_log.sh`）

## 1. 脚本实现与规范要点

- 支持 `$1` 必传日志文件路径、`$2` 选传 Top N（通过 `${2:-5}` 默认为 `5`）
- 参数缺失或文件不存在时，将错误提示输出到标准错误 `>&2` 并返回退出码 `1`
- 使用 `wc -l < "${log_file}"` 仅输出纯数字行数（不附带文件名）
- 通过 `shellcheck` 静态检查零警告

```bash
#!/bin/bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
    echo "Usage: $0 <log_file> [top_n]" >&2
    exit 1
fi

log_file="$1"
top_n="${2:-5}"

if ! [[ -f "${log_file}" ]]; then
    echo "Error: file not found: ${log_file}" >&2
    exit 1
fi

echo "=== Log Analysis Report: ${log_file} ==="
echo "Total lines: $(wc -l < "${log_file}")"
echo "--- Top ${top_n} IPs ---"
awk '{print $1}' "${log_file}" | sort | uniq -c | sort -nr | head -n "${top_n}"
echo "--- HTTP Status Codes ---"
awk '{print $9}' "${log_file}" | sort | uniq -c | sort -nr
echo "--- Error Requests (>= 400) ---"
awk '$9 >= 400 { sum += 1; print $0 } END { print "Total errors:", sum+0 }' "${log_file}"
```

## 2. 验收测试输出

```bash
$ shellcheck /home/second/ops-journey/scripts/analyze_log.sh
# 零警告通过

$ ./scripts/analyze_log.sh /tmp/test_access.log 2
=== Log Analysis Report: /tmp/test_access.log ===
Total lines: 10
--- Top 2 IPs ---
      3 203.0.113.8
      3 192.168.1.10
--- HTTP Status Codes ---
      4 200
      3 404
      1 502
      1 500
      1 403
--- Error Requests (>= 400) ---
192.168.1.10 - - [16/Dec/2026:10:01:12 +0800] "GET /favicon.ico HTTP/1.1" 404 512
203.0.113.8 - - [16/Dec/2026:10:01:20 +0800] "GET /admin HTTP/1.1" 403 256
203.0.113.8 - - [16/Dec/2026:10:01:30 +0800] "GET /.env HTTP/1.1" 404 512
10.0.0.5 - - [16/Dec/2026:10:02:01 +0800] "POST /api/chat HTTP/1.1" 500 128
203.0.113.8 - - [16/Dec/2026:10:02:10 +0800] "GET /wp-login.php HTTP/1.1" 404 512
10.0.0.5 - - [16/Dec/2026:10:02:20 +0800] "POST /api/chat HTTP/1.1" 502 256
Total errors: 6
```

## 今日勘误与纠错

1. **`set -euo pipefail` 拼写**：误写为 `set -euo pipeline` 导致脚本第 2 行直接报错退出；记忆口诀为 `pipe`（管道）+ `fail`（失败）。
2. **`!` 取反空格（`SC1035`）**：`if ![[ ... ]]` 缺少空格会报语法错，必须写成 `if ! [[ ... ]]`（或 `if [[ ! ... ]]`）。
3. **多余的 `cat`（`SC2002`）**：`cat file | head -n 1` 可直接简化为 `head -n 1 file`。
4. **`echo $?` vs `exit $?`**：终端误敲 `exit $?` 会直接关闭当前 Bash 终端进程；查看上条命令退出码应敲 `echo $?`。
5. **`awk` 忘写文件路径会卡住**：`awk` 末尾未写 `"${log_file}"` 时会一直等待键盘标准输入，表现为终端卡死（需 `Ctrl+C` 中断）。
6. **`END { print sum+0 }` 防空输出**：当日志中 0 条报错时，`sum` 未累加直接打印会输出空行，写成 `sum+0` 可确保稳稳输出 `0`。
