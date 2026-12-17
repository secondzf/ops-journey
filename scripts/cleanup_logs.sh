#!/bin/bash
set -euo pipefail

if [[ $# -eq 0 ]]; then
    echo "Usage: $0 <target_dir> [days]" >&2
    exit 1
fi

target_dir="$1"
days="${2:-7}"

if ! [[ -d "${target_dir}" ]]; then
    echo "ERROR! Please check the dir." >&2
    exit 1
fi

tmp_list=$(mktemp)
trap 'rm -f "$tmp_list"' EXIT

find "${target_dir}" -maxdepth 1 -type f -name "*.log" -mtime +"${days}" > "${tmp_list}"

if ! [[ -s "${tmp_list}" ]]; then
    echo "No logs older than ${days} days."
    exit 0
fi

mkdir -p "${target_dir}/archive"
tar -czvf "${target_dir}/archive/logs_$(date '+%Y%m%d_%H%M%S').tar.gz" -T "${tmp_list}" && xargs -a "${tmp_list}" rm -f
