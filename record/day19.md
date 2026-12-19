# Day 19 (2026-12-19) - Git 协作流实战与底层原理

> 今日目标：在 `/tmp/git_lab` 完整实操分支切换、合并冲突解决、`git stash` 草稿箱、`git restore` 撤销、`git revert` 安全回退，并彻底打通 Git 底层“保险箱 + 清单 + 指针”模型。

---

## 一、底层原理：Git 到底是怎么存文件和切分支的？

### 1. Git vs GitHub
| 对比项 | Git | GitHub |
| :--- | :--- | :--- |
| **本质** | 安装在本地的**版本控制软件**（可完全离线运行） | 互联网上的**代码托管平台 & 协作社区** |
| **核心动作** | `commit` 本地拍照存档、开分支、合并冲突 | `push`/`clone` 云端同步、Issues、PR 审核、CI |

> 一句话：`git commit` 已经在本地 `.git/` 完成了正式存档；`git push` 只是把本地存档上传一份到 GitHub。

### 2. “历史快照”是如何记录与恢复的？（`.git/objects/` 保险箱模型）
整个项目目录下**永远只有唯一一份真实文件（工作区 / 桌面）**，分支并不是多个文件夹。每次执行 `git add` + `git commit` 时，Git 会在 `.git/` 中完成四步：
1. **存内容（`blob` 对象）**：把改动后的文件内容压缩并计算哈希（如 `a1b2c3...`）存入 `.git/objects/`；未改动的文件直接复用老哈希（类似硬链接省空间）。
2. **列清单（`tree` 对象）**：记录此刻每个文件名分别指向保险箱里的哪个内容哈希。
3. **写卡片（`commit` 对象，如 `8f92ea6`）**：记录本次 `tree` 清单指针、上一次提交 `parent` 指针、作者时间与备注。
4. **移书签（`.git/refs/heads/main`）**：分支本质上只是存着当前最新提交哈希（40 位字符）的纯文本指针；`HEAD` 则指向“你当前人站在哪个分支/提交上”。

切换分支（`git switch`）时，Git 只是顺着目标分支书签找到对应的 `tree` 清单，把保险箱里的文件解压写回当前桌面。

### 3. 为什么未 `commit` 的改动必须用 `git stash`？
还没 `commit` 的改动在保险箱里没有任何备份，属于**“无主草稿”**：
* 若目标分支对同一个文件做了不同修改，Git 怕切换时覆盖丢失你的草稿 → **报错拒绝切换**。
* 若目标分支该文件与当前分支内容一致，Git 不需要覆盖它 → **允许切换，但未提交草稿会直接“粘”到新分支上**，容易误提交到错误分支。
* 因此养成习惯：**切分支前先看 `git status -s`，工作区非空就先 `commit` 或 `stash`。**

---

## 二、仓库初始化与分支合并冲突实战

### 1. 初始化、建分支与分叉树
```bash
second@DESKTOP-I6EEPPQ:/tmp$ mkdir git_lab && cd git_lab
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git init -b main
Initialized empty Git repository in /tmp/git_lab/.git/

second@DESKTOP-I6EEPPQ:/tmp/git_lab$ echo "default conf" > app.conf
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git add . && git commit -m "init"
[main (root-commit) a860332] init
 1 file changed, 1 insertion(+)
 create mode 100644 app.conf

second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git switch -c fore_port
Switched to a new branch 'fore_port'
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ echo "port=8080" > app.conf
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git add . && git commit -m "set port"
[fore_port cafb3aa] set port
 1 file changed, 1 insertion(+), 1 deletion(-)

# 切回 main 改同一行并提交（3a70f78）后查看分叉树：
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git log --graph --oneline --all
* 3a70f78 (HEAD -> main) main port set
| * cafb3aa (fore_port) set port
|/  
* a860332 init
```
* `git init -b main`：初始化仓库并指定主分支名为 `main`（`.git/` 即仓库全部元数据的存放处，删掉目录或 `.git` 即彻底清除）。
* `git commit -m "..."`：`-m`（`--message`）直接在命令行写提交说明，避免弹出编辑器。
* `git switch -c <分支>`：创建并切换分支（`-c` = create）。
* `git log --graph --oneline --all`：从下往上按时间绘制全部分支树（最新提交在最顶，`HEAD -> main` 表示当前所在位置）。

### 2. 触发冲突与手动裁决
```bash
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git merge fore_port
Auto-merging app.conf
CONFLICT (content): Merge conflict in app.conf
Automatic merge failed; fix conflicts and then commit the result.

second@DESKTOP-I6EEPPQ:/tmp/git_lab$ cat app.conf
```
```text
  <<<<<<< HEAD
  port=9090
  =======
  port=8080
  >>>>>>> fore_port
```
```bash
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ echo "port=7070" > app.conf
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git add app.conf && git commit -m "resolve conflict"
[main 8f92ea6] resolve conflict

second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git log --graph --oneline --all
*   8f92ea6 (HEAD -> main) resolve conflict
|\  
| * cafb3aa (fore_port) set port
* | 3a70f78 main port set
|/  
* a860332 init
```
* **冲突本质**：同一行在两分支被改成了不同内容，Git 暂停合并并插入标记（`=======` 上方为当前 `HEAD`，下方为传入分支 `fore_port`），等待人工裁决；若中途反悔可直接 `git merge --abort` 退出合并。
* **解决开关**：删掉冲突标记、改成最终想要的任意内容（哪怕是全新的 `port=7070`，也无需与任一分支一致），然后手动 **`git add` + `git commit`** 即正式完成合并。

---

## 三、`git status -s`、`git stash` 与 `git restore`

```bash
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ echo "host=localhost" >> app.conf
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git status -s
 M app.conf

second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git stash
Saved working directory and index state WIP on main: 8f92ea6 resolve conflict

second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git stash pop
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
        modified:   app.conf

no changes added to commit (use "git add" and/or "git commit -a")
Dropped refs/stash@{0} (109c39c1ec51ac4adcbc42cffa8d91120bfc96f3)

second@DESKTOP-I6EEPPQ:/tmp/git_lab$ cat app.conf
port=7070
host=localhost
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git restore app.conf
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ cat app.conf
port=7070
```
* **`git status -s` 两列状态位**：第 1 列表示已 `add` 进暂存区（如 `M  file`），第 2 列表示仅在工作区修改未 `add`（如 ` M app.conf`），`??` 表示未追踪的新建文件。
* **`git stash` 三动词**：`git stash` 存进草稿箱并清空工作区；`git stash list` 查看清单；`git stash pop` 取出恢复并从草稿箱删除（若只想应用不删除则用 `apply`）。
* **`git restore <file>`**：丢弃工作区未 `add` 的修改，还原回最近一次提交（或暂存区）状态。

---

## 四、安全撤回提交：`git revert` vs `git reset`

```bash
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ echo "error" >> app.conf
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git add app.conf && git commit -m "error"
[main b844760] error
 1 file changed, 1 insertion(+)

second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git revert --no-edit HEAD
[main b8eeb2f] Revert "error"
 Date: Sat Dec 19 12:34:41 2026 +0800
 1 file changed, 1 deletion(-)
```
* **`git revert <commit>`**：不抹掉旧历史，而是**追加一条反向提交**抵消错误改动（`1 insertion(+)` → `1 deletion(-)`）。已 `push` 到 GitHub/开源项目的公共分支**必须用 `revert`**。
* **`git reset`**：直接抹掉/回退提交历史，仅适用于本地尚未 `push` 的私有提交。

---

## 五、三层状态撤回与今日勘误

### 1. 误 `add` 进暂存区后的撤回（“两不管”中间层）
```bash
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ echo "error" >> app.conf
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git add app.conf
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git revert --no-edit HEAD
error: your local changes would be overwritten by revert.
hint: commit your changes or stash them to proceed.
fatal: revert failed

second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git restore app.conf
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ cat app.conf
port=7070
error

second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git restore --staged app.conf
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ git restore app.conf
second@DESKTOP-I6EEPPQ:/tmp/git_lab$ cat app.conf
port=7070
```
* **原因**：只 `add` 没 `commit` 时，改动躺在暂存区。`git revert` 无法撤回未提交的内容；直接 `git restore app.conf` 只是从暂存区还原到工作区，所以 `error` 还在。
* **正确撤回**：先用 `git restore --staged <file>` 把文件从暂存区退回工作区，再用 `git restore <file>` 丢弃修改。

### 2. 今日小勘误
1. **`git status -` 漏敲 `s`**：末尾单独的 `-` 会被 Git 当成文件名路径过滤，导致明明改了文件却输出 `working tree clean`；短格式应为 `git status -s`。
2. **`git revert --no-edit app.conf` 报错 `bad revision`**：`revert` 后面接的是**提交引用/哈希**（如 `HEAD` 或 `b844760`），不是文件路径。
3. **Markdown 笔记中写冲突标记**：VS Code 检测到顶格 `<<<<<<<`、`=======`、`>>>>>>>` 会自动渲染成交互式冲突按钮；在代码块中整体缩进 2 个空格即可保持纯文本展示。
