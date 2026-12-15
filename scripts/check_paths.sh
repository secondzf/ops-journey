#!/bin/bash
set -euo pipefail
if [[ $# -eq 0 ]]; then
    echo "未传参"
    echo "Usage: $0 <path1> [path2 ...] "
    exit 1
fi

for path in "$@"; do
    echo "${path}"
    if [[ -f ${path} ]]; then
        echo "文件"
    elif [[ -d ${path} ]]; then
        echo "文件夹"
    else
        echo "不存在"
    fi
done