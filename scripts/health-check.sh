#!/bin/bash
avail_mb=$(free -m | awk '/^Mem:/ {print $7}')
disk_pct=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
status=0

echo "=== System Health Report ($(date '+%Y-%m-%d %H:%M:%S')) ==="
echo "Uptime: $(uptime -p)"
echo "Available Memory: ${avail_mb} MB"
echo "Disk Usage (/): ${disk_pct}%"

if [ "$avail_mb" -lt 1024 ]; then
    echo "[WARN] Available memory is below 1024 MB."
    status=1
fi

if [ "$disk_pct" -gt 80 ]; then
    echo "[WARN] Disk usage is above 80%."
    status=1
fi

if [ "$status" -eq 0 ]; then
    echo "[OK] System health is good."
fi

exit "$status"