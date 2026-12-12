# day12

## 1. `cron` 定时任务实战

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ systemctl status cron --no-pager
● cron.service - Regular background program processing daemon
     Loaded: loaded (/usr/lib/systemd/system/cron.service; enabled; preset: enabled)
     Active: active (running) since Sat 2026-12-12 19:06:24 CST; 18min ago
       Docs: man:cron(8)
   Main PID: 169 (cron)
      Tasks: 1 (limit: 9331)
     Memory: 708.0K (peak: 2.4M)
        CPU: 17ms
     CGroup: /system.slice/cron.service
             └─169 /usr/sbin/cron -f -P
```

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ crontab -e
no crontab for second - using an empty one

Select an editor.  To change later, run 'select-editor'.
  1. /bin/nano        <---- easiest
  2. /usr/bin/vim.basic
  3. /usr/bin/vim.tiny
  4. /bin/ed

Choose 1-4 [1]: 1
crontab: installing new crontab
```

- 先确认 `cron` 服务处于 `active (running)` 状态
- 首次运行 `crontab -e` 会让选择编辑器，选 `1`（`nano`）最简单直观（后续可用 `select-editor` 修改）

```bash
second@DESKTOP-I6EEPPQ:~/ops-journey$ crontab -l
# m h  dom mon dow   command
```

- `crontab -l`：查看当前用户的定时任务列表；`crontab -e`：编辑定时任务；`crontab -r`：清空当前用户的所有定时任务
- 在文件末尾追加测试任务（**必须写绝对路径**，并用 `>>` 追加日志 + `2>&1` 合并报错）：
  ```cron
  * * * * * /home/second/ops-journey/scripts/health-check.sh >> /tmp/health_cron.log 2>&1
  ```
- 清理测试任务：用 `crontab -e` 删掉对应行保存即可（或 `crontab -r`）

## 2. `cron` 五颗星时间表达式速查

5 个字段依次对应：**`分(0-59)  时(0-23)  日(1-31)  月(1-12)  周(0-7)`**（可用 `crontab.guru` 校验）：

| 表达式 | 含义 |
| :--- | :--- |
| `* * * * *` | 每分钟执行一次 |
| `*/3 * * * *` | 每 3 分钟执行一次 |
| `10 * * * *` | 每小时第 10 分钟执行一次 |
| `0 2 * * *` | 每天凌晨 2:00 执行一次 |
| `0 2 1 * *` | 每月 1 号凌晨 2:00 执行一次 |
| `0 6,18 * * *` | 每天 6:00 和 18:00 各执行一次 |
| `0 9 * * 1-5` | 每周一到周五 9:00 执行一次 |

- 规律：`*` 代表每个单位都触发；想要“每 N 小时/每 N 天”只跑一次，前面的分/时必须写死具体数字（如 `0`），不能留 `*`

## 今日勘误与纠错

1. **重定向合并写法笔误**：笔记第 79 行文字说明误写为 `2&>1`，正确写法是 **`2>&1`**（记忆口诀：将 `2` 的输出 `>` 合并 `&` 到 `1`，如 `>> /tmp/health_cron.log 2>&1`）。

## 3. 复习记录（Day 01 – Day 11 答疑）

1. **`grep "Model name\|CPU(s):"` vs `grep -E "Model name|CPU(s):"`（Day 01 回顾）**：
   - 不加 `-E`（基础正则）时，`|`、`(`、`)` 都是普通字符，需写 `\|` 才表示“或”，而 `(s)` 无需转义即可匹配字面括号。
   - 加上 `-E`（扩展正则）后，`|` 直接表示“或”，但 `(` `)` 也变成正则分组符；因此要匹配字面括号需转义为 `grep -E "Model name|CPU\(s\):"`（或简写为 `grep -E "Model name|CPU"`）。
2. **`df -h` 中的 `/dev/sdd` 与 `/dev/sdb`（Day 01 回顾）**：
   - **`/dev/sdd ... 1% /`**：挂载在根目录 `/` 的**真正系统主盘**，Ubuntu 所有日常目录都在上面，线上巡检重点盯它的使用率。
   - **`/dev/sdb ... 100% /usr/src/linux-headers-...`**：WSL2 自动挂载的**只读内核头文件镜像**（出厂即打包满 97M），显示 `100%` 属正常现象，无需处理也不要误以为磁盘已满。
3. **为什么 `/dev/sdd` 显示 `1007G`，比宿主机物理盘还大？（Day 01 回顾）**：
   - `/dev/sdd` 不是远程盘，而是本机 WSL2 的**动态扩容虚拟磁盘（`ext4.vhdx`）**，微软默认把上限设为 1TB，但实际在 Windows 上用多少占多少（约 2.4G）；不过若宿主机 `D:\` 真实空间耗尽，WSL2 同样会写满报错。
   - 到了真实云服务器上，`df -h` 看到的就是实际挂载盘，日常只要 `df -h`（容量）和 `df -ih`（Inode）都健康就基本无大碍。
4. **`ss -tulnp` 中的 `fd=22` 与 `127.0.0.1`（Day 01 回顾）**：
   - `fd=22` **不是 22 端口**：`fd` 是**文件描述符（File Descriptor）**——可以理解为每个进程自己的“资源编号账本”（`0` 标准输入、`1` 标准输出、`2` 标准错误，之后每打开一个文件或网络连接就依次发号 `3, 4... 22`）；不同进程的 `fd` 编号互不干扰。真正的监听端口是 `Local Address:Port` 列的 **`37453`**。
   - 监听 IP 看安全性：`127.0.0.1` 仅限本机内部访问（安全），`0.0.0.0` 则对所有网卡开放（若在公网需重点加固，如 SSH 默认 `22` 端口）。
5. **`awk` 多条件结构确认（Day 06 / Day 09 回顾）**：
   - `BEGIN` 和 `END` 本身就是特殊时机条件（读前 / 读后），后面直接跟 `{动作}`，不写其他条件；中间逐行处理可以连写多组 `条件 {动作}`（例如 `awk '{sum += $10} $9 >= 400 {err++} END {print sum, err}'`）。
6. **`sed '/^[[:space:]]*#/d; /^[[:space:]]*$/d'` 正则解析（Day 06 进阶回顾）**：
   - `[[:space:]]`：固定写法，代表“任意一个空白字符（空格或 Tab 键）”。
   - `*` 在正则中表示“前面的字符重复 0 次或多次”；因此两条规则分别用于删除“带缩进空格的 `#` 注释行”以及“内部混有空格/Tab 的假空行”。

