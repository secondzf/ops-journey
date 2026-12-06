# day06

## 1. 按列提取与过滤（`awk`）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ awk -F':' '$NF == "/bin/bash" {print $1, $7}' /etc/passwd
root /bin/bash
second /bin/bash
```

- `awk` 默认按连续空白符（空格/Tab）分列，也可用 `-F':'` 指定分隔符
- `'条件 {动作}'` 结构：`$NF == "/bin/bash"` 表示只匹配最后一列（`$NF`）等于 `/bin/bash` 的行；`{print $1, $7}` 打印第 1 列与第 7 列

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ awk '{print $3}' /var/log/syslog | sort | uniq -c | sort -nr | head -n 10
    443 kernel:
    185 systemd[1]:
     27 systemd-timesyncd[110]:
     23 systemd[359]:
     18 snapd[177]:
     16 wsl-pro-service[185]:
     14 systemd-resolved[109]:
     12 wsl-pro-service[21738]:
     10 python3[17990]:
      6 wsl-pro-service[7709]:
```

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ awk {print $3} /var/log/syslog | sort | uniq -c | sort -nr | head -n 10
awk: cmd. line:1: {print
awk: cmd. line:1:       ^ unexpected newline or end of string
```

- `awk` 输出的是标准文本流，可继续用管道组合 `sort` / `uniq` 统计分析
- `awk` 脚本**必须加单引号 `''`**：不加引号会被空格截断；用双引号 `""` 时 `$3` 会被 Bash 提前展开成空值

## 2. 流编辑、过滤与替换（`sed` 与重定向）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ sed '/^#/d; /^$/d' /etc/login.defs | head -n 5
MAIL_DIR        /var/mail
FAILLOG_ENAB            yes
LOG_UNKFAIL_ENAB        no
LOG_OK_LOGINS           no
SYSLOG_SU_ENAB          yes

second@DESKTOP-I6EEPPQ:~/ops-journey$ cat /etc/login.defs | head -n 5
#
# /etc/login.defs - Configuration control definitions for the login package.
#
# Three items must be defined:  MAIL_DIR, ENV_SUPATH, and ENV_PATH.
# If unspecified, some arbitrary (and possibly incorrect) value will
```

- `sed '/^#/d; /^$/d'`：过滤配置文件中的注释行与空行（仅改变输出，不动原文件）：
  - `/.../` 表示正则匹配；`^` 是行首、`$` 是行尾、`d` 是删除
  - `/^#/d` 删除 `#` 开头的注释行；`/^$/d` 删除行首与行尾相连的空行

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ echo -e "port=80\nhost=localhost\nport=80" > /tmp/day06review.conf && cat /tmp/day06review.conf
port=80
host=localhost
port=80
```

- `echo -e`：开启转义解析，使 `\n` 生效为换行
- `>` 为**覆盖写入**（会先清空原文件），`>>` 为**追加写入**（保留原内容）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ sed 's/80/8080/' /tmp/day06review.conf && cat /tmp/day06review.conf
port=8080
host=localhost
port=8080
port=80
host=localhost
port=80

second@DESKTOP-I6EEPPQ:~/ops-journey$ sed -i 's/80/8080/' /tmp/day06review.conf && cat /tmp/day06review.conf
port=8080
host=localhost
port=8080
```

- `sed 's/80/8080/'`：将每行第一个匹配到的 `80` 替换为 `8080`（必须有三条 `/` 收尾，不改原文件）；加 `g`（`s/80/8080/g`）则替换整行所有匹配
- `sed -i`：原地修改原文件（建议先不加 `-i` 预览确认）

## 附录——Bandit 记录（Level 9–10）

- **Level 9 → 10**：`strings` 从二进制/混杂文件中提取连续可读 ASCII 字符串（`-n 8` 可过滤掉过短的杂音）
  ```bash
  bandit9@bandit:~$ strings -n 8 data.txt | head -n 10
  ========== the
  ========== password
  ========== is
  ediG=N$W
  USRzd@,+
  ========== <bandit10_password>
  &9~\PpalH
  ```
- **Level 10 → 11**：`base64` 将任意二进制数据编码为由 `A-Z`、`a-z`、`0-9`、`+`、`/` 组成的纯文本（字节长度不是 3 的整数倍时末尾用 `=` 补位），它是**编码而非加密**；`base64 -d` 可将其解码还原

## 今日勘误与纠错

1. **`awk` 报错与双引号问题**：
   - 原理解：“加 `''` 防止参数被截断”。
   - 严谨机制：命令传给 `awk` 前 **Shell 会先解析一遍**——不加引号时 `{print $3}` 被空格拆成 `{print` 和 `$3}`，`$3` 被 Shell 展开为空后只剩残缺的 `{print`，导致报语法错；而双引号 `""` 虽防住了空格拆分，但**不会阻止 `$3` 展开**，会让 `awk` 静默变成 `{print }`（打印整行），比报错更危险。因此必须用**单引号 `''`**。
2. **`sed` 不是“筛选行输出”**：
   - 原理解：“`sed` 可以筛选满足条件的行输出”。
   - 严谨说法：`sed` 是流编辑器，默认把所有行原样输出；`d` 是删除匹配行、`s` 是替换内容。真正只筛选匹配行输出是 `sed -n '/pattern/p'`。
3. **`base64` 的适用对象与补位规则**：
   - 原理解：“把文本转成 `a-z`、`A-Z`、`0-9` 并在末尾补 `=`”。
   - 严谨说法：编码对象是**任意二进制数据**，字符集共 64 个（含 `+` 和 `/`），且只有数据长度不是 3 字节整数倍时才在末尾用 `=` 补位（并非每次都补）；注意它是编码不是加密。
4. **`strings` 的定义**：
   - 更准确说法：从文件（尤其是二进制文件）中提取连续的可打印字符序列，`-n` 指定最小长度（默认 4）。

## 附录——进阶拓展（仅作了解，后续实战再用）

- **配置修改的幂等性与自动备份**：`sed -i 's/80/8080/'` 重复执行两次会把 `8080` 变成 `808080`；生产脚本应精确锚定整行并留备份：`sed -i.bak 's/^port=80$/port=8080/' 文件`。
- **兼容缩进空格的注释清理**：`sed '/^[[:space:]]*#/d; /^[[:space:]]*$/d'` 可一并清掉前面带空格的注释和空白行。
- **合并同服务不同 PID 的日志统计**：`awk '{print $3}' /var/log/syslog | sed 's/\[[0-9]*\]//' | sort | uniq -c | sort -nr | head` 可把 `wsl-pro-service[185]`、`[21738]` 等合并统计。
- **其余小习惯**：`cat file | head -n 5` 可简写为 `head -n 5 file`；写跨平台脚本时 `printf` 比 `echo -e` 行为更统一。

