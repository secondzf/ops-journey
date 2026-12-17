#!/bin/bash
set -euo pipefail

min_mem_mb="${1:-1024}"
max_disk_pct="${2:-80}"
avail_mb=$(free -m | awk '/^Mem:/ {print $7}')
disk_pct=$(df -P -h / | awk 'NR==2 {print $(NF-1)}' | sed 's/%//')
status=0

echo "=== System Health Report ($(date '+%Y-%m-%d %H:%M:%S')) ==="
echo "Uptime: $(uptime -p)"
echo "Available Memory: ${avail_mb} MB"
echo "Disk Usage (/): ${disk_pct}%"

check_memory() {
    if [[ "${avail_mb}" -lt "${min_mem_mb}" ]]; then
        echo "[WARN] Available memory is below ${min_mem_mb} MB."
        status=1
    fi
}

check_disk() {
    if [[ "${disk_pct}" -gt "${max_disk_pct}" ]]; then
        echo "[WARN] Disk usage is above ${max_disk_pct}%."
        status=1
    fi
}

check_memory
check_disk

if [[ "${status}" -eq 0 ]]; then
    echo "[OK] System health is good."
fi

exit "${status}"
