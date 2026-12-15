# day15

> 本日内容：Bash 脚本基础语法（变量、传参、分支、循环、数组、函数）与工程安全三件套（`set -euo pipefail` / `trap` / `shellcheck`）

## 1. 批量路径检查脚本（`scripts/check_paths.sh`）

```bash
#!/bin/bash
# 告诉系统使用 bash 解释器运行
set -euo pipefail
# -e: 任意命令报错退出；-u: 引用未定义变量报错；-o pipefail: 管道中任意环节报错均判失败

if [[ $# -eq 0 ]]; then # [[ ]] 更安全，内侧两边必须留空格
    # "$#" 是传入参数数量；数字比较：-eq -ne -gt -lt -ge -le (equal/greater/less than)
    echo "未传参"
    echo "Usage: $0 <path1> [path2 ...]"
    # "$0" 指代脚本自身，"$1" "$2" "$3"... 分别是传入的第 1、2、3... 个参数
    exit 1
fi

for path in "$@"; do # "$@" 和变量引用都要加双引号防空格拆裂
    echo "${path}"   # 使用 ${path} 取出变量的值
    if [[ -f "${path}" ]]; then
        echo "文件"
    elif [[ -d "${path}" ]]; then
        echo "文件夹"
    else
        echo "不存在"
    fi
done
```

调试与验证输出：

```bash
second@DESKTOP-I6EEPPQ:/tmp/bash_lab$ ./check_paths.sh
./check_paths.sh: line 3: syntax error in conditional expression: unexpected token `;'
./check_paths.sh: line 3: syntax error near `;'
./check_paths.sh: line 3: `if [[ $# -eq 0]]; then'

second@DESKTOP-I6EEPPQ:/tmp/bash_lab$ ./check_paths.sh
未传参
Usage: ./check_paths.sh <path1> [path2 ...] 
second@DESKTOP-I6EEPPQ:/tmp/bash_lab$ echo $?
1

second@DESKTOP-I6EEPPQ:/tmp/bash_lab$ ./check_paths.sh ~/ops-journey/README.md ~/ops-journey/record /no_such_path
./check_paths.sh: line 11: conditional binary operator expected
./check_paths.sh: line 11: syntax error near `-f'
./check_paths.sh: line 11: `    if [[ ${path} -f "$p" ]]; then'

second@DESKTOP-I6EEPPQ:/tmp/bash_lab$ ./check_paths.sh ~/ops-journey/README.md ~/ops-journey/record /no_such_path
/home/second/ops-journey/README.md
文件
/home/second/ops-journey/record
文件夹
/no_such_path
不存在
```

## 2. 数组遍历与函数封装（`scripts/count_dirs.sh`）

```bash
#!/bin/bash
set -euo pipefail

count_dir() { # 定义函数，括号内不写形参
    if [[ $# -eq 0 ]]; then
        echo "未传参"
        return 1
    fi
    if [[ -d "$1" ]]; then
        # 限定深度既让统计仅针对当前层，也防止递归无权限子目录返回退出码 1 触发 pipefail 提前退出
        find "$1" -mindepth 1 -maxdepth 1 | wc -l
    else
        echo "不存在"
    fi
}

dirs=("/etc" "/var/log" "/tmp" "/no_such_dir") # () 定义数组，下标从 0 开始
for d in "${dirs[@]}"; do # 访问数组全部元素需要用 [@]
    count_dir "$d"
done
```

```bash
second@DESKTOP-I6EEPPQ:/tmp/bash_lab$ ./count_dirs.sh
176
33
11
不存在
```

## 3. 静态检查与自动清理钩子（`shellcheck` & `trap`）

- `shellcheck`：静态检查 Bash 脚本隐患（安装：`sudo apt update && sudo apt install -y shellcheck`，其中 `apt` 为 Ubuntu 系统软件管理器，类似 Python 的 `pip`）。

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ shellcheck ~/ops-journey/scripts/check_paths.sh ~/ops-journey/scripts/count_dirs.sh ~/ops-journey/scripts/health-check.sh

In /home/second/ops-journey/scripts/check_paths.sh line 9:
for path in $@; do
            ^-- SC2068 (error): Double quote array expansions to avoid re-splitting elements.

In /home/second/ops-journey/scripts/count_dirs.sh line 5:
        ls -la ${target} 2>/dev/null | wc -l
        ^--------------------------^ SC2012 (info): Use find instead of ls to better handle non-alphanumeric filenames.
               ^-------^ SC2086 (info): Double quote to prevent globbing and word splitting.

In /home/second/ops-journey/scripts/count_dirs.sh line 13:
for d in ${dirs[@]};do
         ^--------^ SC2068 (error): Double quote array expansions to avoid re-splitting elements.
```

- **`trap` 自动善后钩子**（类似 Python `try ... finally`，脚本正常退出、报错或被 `Ctrl+C` 中断时必删临时文件）：

```bash
tmp_dir=$(mktemp -d)
trap 'rm -rf "$tmp_dir"' EXIT
```

## 今日勘误与纠错

1. **`[[ ... ]]` 括号空格与运算符位置**：`[[ $# -eq 0]]` 漏空格会报语法错；`-f` 是单目文件测试符，不能写成 `${path} -f "$p"`，应为 `[[ -f "${path}" ]]`。
2. **`set -euo pipefail` 拼写与 `-o pipefail` 熔断**：原文第 52 行误写为 `pipeline`，正确为 **`pipefail`**；开启后 `find` 递归遇无权限子目录返回退出码 `1` 会直接中断整脚本，统计当前层应加 `-mindepth 1 -maxdepth 1`。
3. **数组索引与展开**：Bash 数组下标从 **`0`** 开始（`${dirs[0]}`），不同于脚本/函数参数从 **`1`** 开始（`$1`）；`${dirs}` 不加 `[@]` 只取第 1 个元素，遍历 `"$@"` 与 `"${dirs[@]}"` 均需加双引号（`SC2068`/`SC2086`）。
4. **`shellcheck` `SC2012`**：生产脚本建议用 `find ... | wc -l` 替代 `ls | wc -l`，避免特殊带换行文件名导致行数统计出错。
5. **路径与拼写细节**：在 VS Code 建临时文件先在终端 `mkdir -p` 再 `code 文件名`，避免输入 Windows 反斜杠 `\`；英文缩写 `equal` / `less than` 拼写顺手修正。
