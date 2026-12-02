#!/bin/bash
echo "=== System Health Report ($(date '+%Y-%m-%d %H:%M:%S')) ==="
echo "Uptime: $(uptime -p)"
echo "Free Memory: $(free -h | awk '/^Mem:/ {print $7}')"
echo "Disk Usage (/): $(df -h / | awk 'NR==2 {print $5}')"
