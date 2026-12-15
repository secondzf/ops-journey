#!/bin/bash
set -euo pipefail
count_dir(){
    local target="$1"
    if [[ -d ${target} ]]; then
        find "${target}" -maxdepth 1 -mindepth 1 2>/dev/null | wc -l
    else
        echo "不存在"
    fi
}

dirs=("/etc" "/var/log" "/tmp" "/no_such_dir")

for d in "${dirs[@]}";do
    count_dir "$d"
done