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
