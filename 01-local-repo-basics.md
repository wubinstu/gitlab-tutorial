# 第一节 本地仓库基本练习

推荐一个 Git 命令学习的网站：

[https://learngitbranching.js.org](https://learngitbranching.js.org/)

[https://help.gitee.com/learn-Git-Branching](https://help.gitee.com/learn-Git-Branching)

Git 命令是通用的，Windows、Linux 都可以使用。

## 1.01 下载和安装

访问官网 [https://git-scm.com/downloads](https://git-scm.com/downloads)

![下载和安装Git](references/screenshots/1.01_01_下载和安装Git.png)

安装时双击 exe 文件, 无脑下一步即可.

如果你正在使用Debain系列发行版的Linux如Ubuntu, 执行:

```bash
sudo apt update && sudo apt install -y git
# 安装Linux版本的git
```

如果使用的是RedHat系列发行版的Linux如CentOS, 将上述命令中 apt 替换为 yum

注意:

第一节本地git命令行演示基于Ubuntu Linux bash 环境, 部分shell指令在Windows Powershell下不支持, 不过git本身的指令一定是通用的, 这里只是侧重于演示功能, 如果你想要复制粘贴运行一下, 推荐在 Ubuntu 中操作, 比如使用VMware或者WSL都可以, 或者直接使用 git bash here

如果你是Windows系统并且安装完了git, 那么右击菜单中应该有 "Git Bash Here":

参考 [Git安装完成,文件夹下右键菜单不出现出现Git Bash Here 和Git UI Here](https://www.cnblogs.com/VueDi/p/15548816.html)

或者在git安装目录下双击运行 bin/bash.exe:

![命令行环境与GitBash说明](references/screenshots/1.01_02_命令行环境与GitBash说明.png)

无论使用的是 Linux Bash 还是 Git Bash, 基本能够直接执行和还原文档中的命令步骤

如果有些命令不识别, 不要纠结, 看文档上下文说明, windows 肯定能完成这种操作:

比如我给的示例指令是 vim a.txt, 但是假如Git bash 不识别 vim (实际上可以识别), 这个操作单纯就是打开文件修改内容, 在windows下很简单, 双击打开就行了, 没有必要非得和命令行一样使用指令修改文件

而且命令行只是为了方便更清楚了解git, 实际开发中肯定使用图形化软件如VS2022, VScode, SourceTree, GitKraken, IDEA, CLion 等软件

## 1.02 设置自己的身份

```bash
git config --global user.name "百十七"
# 设置自己的名称
git config --global user.email "baishiqi@example.com"
# 设置自己的邮箱
```

- 这里的名称类似于 QQ/微信的头像和网名，可以任意指定，无需使用真名，也不用于远程仓库的身份验证。邮箱同理，本地 Git 不会验证邮箱是否真实存在。

- 这两个设置只用于生成 commit 时添加作者元信息，只是一种标记，无法证明提交者身份。

- 因此可以修改 user.name 和 user.email，使本地 git log 和远程页面显示的作者“看起来”像别人，但这只是元数据伪装。

- 向主仓库 push 仍需要额外的身份验证和授权。主仓库通常由可信的开发者、维护者或所有者管理，并受权限控制。

- `--global` 表示用户级配置。执行这两条命令会写入 `~/.gitconfig`；Windows 下通常位于 `C:\Users\<YourName>\.gitconfig`，也可用 `%USERPROFILE%` 表示用户目录。

- 推荐使用 `--global`，这样只需设置一次，所有本地仓库都会使用该用户级配置。

- 如果有特殊需求，可将 `--global` 替换为 `--local`，使身份设置只在当前仓库生效。仓库级配置优先级高于用户级，存储在 `.git/config`。

![配置用户名和邮箱](references/screenshots/1.02_01_配置用户名和邮箱.png)

## 1.03 创建仓库 (git init)

新建一个新的文件夹或者进入现有的项目文件夹, 检查是否存在 .git 文件(夹), 如果不存在执行:

```bash
mkdir git_test
# 创建一个测试目录
cd git_test
# 进入测试目录
git init
# 初始化仓库 (默认)
git init -b main
# -b 表示初始的分支名称
```

创建一个新的仓库, 文件夹下将会出现一个 .git 文件夹, 前面的小数点表示 "隐藏文件", 这是 Linux 的命名风格 (Linux下所有以.开头的文件名表示隐藏文件), Windows的仓库文件夹名称也是一致的(.git), 只不过不同的是文件夹不会隐藏

![创建并初始化仓库](references/screenshots/1.03_01_创建并初始化仓库.png)

## 1.04 第一个提交 (git commit)

git 中的 commit 就是将你已暂存(git add)的文件改动记录下来, 形成一个"快照"; 它包含变更内容,作者,时间和描述信息,像存档一样保存在本地仓库中; 之后你可以随时回滚, 查看历史, 也能把这些改动以提交的方式推送到远程; 用一句话说: commit 就是给代码做"存档", 保留当前进度与说明, 简洁又直观

接下来我们尝试生成第一个提交, 执行:

```bash
echo "Hello" > a.txt
# 新建一个文件并添加任意内容
git add a.txt
# 将新文件添加入暂存区
git commit -m "add a txt"
# 将暂存区提交, -m 指定提交信息 (必要)
git log
# 查看git日志 (提交哈希,作者,日期,日志)
```

![首次暂存并提交](references/screenshots/1.04_01_首次暂存并提交.png)

| commit 4174e7ac… (40位) | 这是提交的 完整 SHA‑1 哈希值, 用于唯一标识这一快照, 可以用来引用, 检出(checkout)或对比历史 |
| --- | --- |
| (HEAD -> main) | 括号内是这个提交对应的 引用或标签名(比如当前分支名, 标签 tag) |
| Author: baishiqi <baishiqi@example.com> | 提交时记录的 作者日期(Author date),包括年月日时间以及时区, 体现了提交内容实际完成的本地时间 |
| 空行 + 四空格 + add a txt | 这是commit的 标题行(subject), 说明此次提交的目的,用 git commit -m "add a txt" 时指定的简短文字描述, 提交体正文(body)在标题下面, 也缩进显示, 关于提交信息的标准化, 见第二节 |

## 1.05 分支的增删改查 (git branch)

在 Git 中, 分支(branch)就像是代码开发中的"平行宇宙"

分支的本质是一个指向commit的指针, 不会复制代码, 创建/删除很轻量

创建一个新分支就像树枝分叉一样, 两个分支互不影响

有了多分支, 可以让代码在不同方向上发展

分支可以让你在不影响主线的前提下, 自由地开发, 尝试和协作的工具

让我们创建第一个开发分支, 执行:

```bash
git branch
# 查看本地所有分支
git branch dev
# 创建一个 dev 分支
git branch -d dev
# (tips) 删除 dev 分支
git branch -m dev release
# (tips) 将 dev 分支重命名为 release 分支
git branch -f dev <commit-hash>
# (tips) 强制将dev分支指向目标提交
```

![查看创建和删除分支](references/screenshots/1.05_01_查看创建和删除分支.png)

## 1.06 HEAD 指针, 分支, 提交的概念

关于HEAD, 提交, 分支, 这三者之间的区别和联系:

- HEAD

HEAD 是一个指向当前检出（checkout）分支或提交的引用。切换分支时 HEAD 会随之更新。当 HEAD 指向分支时，新提交会附加到该分支；处于 detached HEAD 状态时，提交只移动 HEAD，不会自动更新分支。

- COMMIT

提交（commit）是已跟踪文件在暂存区中的快照。每个提交都有一个唯一的 SHA-1 哈希值作为标识，并记录作者、日期和提交说明。通过提交可以追踪项目历史、回滚到之前状态或查看特定更改。

- BRANCH

分支(branch)是 Git 中的一个可移动指针,它指向一系列提交; 默认情况下, Git 创建一个名为 master 或 main 的主分支; 分支允许你在不影响主线开发的情况下进行并行开发; 每个分支都是独立的, 可以独立提交和合并; 分支使得团队协作和多任务处理更加高效; 你可以创建新分支来开发新功能, 修复 bug 或进行实验, 而不会干扰主分支的稳定性

举一个不太恰当的例子, HEAD 就是驾驶员/管理员/方向盘, 分支就是火车头, 提交就是一节车厢, 你的工作区/代码就像车厢的内部是收藏图书的图书馆, 一个git 仓库就是一个火车站:

1. HEAD 一般都是指向一个分支 (驾驶员一般在火车头)

1. HEAD指向哪里仓库工作区就是什么状态 (你能看到什么版本的藏书取决于驾驶员在哪一节车厢/图书馆)

1. git仓库中可以存在多个分支 (火车站内可以有多列火车)

1. HEAD 可以指向任意一个分支（驾驶员可以在任意一个火车头）。

1. HEAD可以指向任意一个具体的提交, "分离态 (detached HEAD)" (驾驶员可以坐在非火车头的任何一个车厢) (这是非正常的状态, 应该引起注意和避免, 临时回退版本等情况时可能会使用)

1. 提交时 HEAD 会基于当前位置创建一个新提交。如果 HEAD 指向分支，分支引用会随之前移；如果 HEAD 处于 detached HEAD 状态，则只有 HEAD 移动，不会自动创建或更新任何分支。若需保留该提交，应先创建分支，例如 `git switch -c <branch>`。

1. 与火车是一列一列的清晰的线形结构不同, 不同分支的前半生可能是共用的, 并且两个不同的分支可以合并, 这个特性更像是树杈一样

![分支的形态](references/diagrams/1.06_分支的形态.png)

可以执行下列命令验证HEAD的存在:

```bash
git status
# 查看工作区状态
git log
# 查看提交状态 (HEAD的位置)
git checkout 4174e7a
# 手动检出到一个具体的提交
git log
# 再次查看HEAD
```

![HEAD指针与检出提交](references/screenshots/1.06_01_HEAD指针与检出提交.png)

除此之外, 我们还可以通过 branch 来查看, HEAD的状态, 这时候 HEAD 使用 * 来表示, 就像这样:

```bash
git branch
# 查看本地分支列表
git checkout main
# 检出到分支而不是具体的提交
git branch
# 再次查看分支列表
git log
# 查看提交日志检查HEAD状态
```

![查看分支列表与切换分支](references/screenshots/1.06_02_查看分支列表与切换分支.png)

## 1.07 分支的合并 (git merge)

git 中 "分支合并" 指的是将一个分支(如 feature)上的改动整合到另一个分支(如 main)上; git 会先找两条分支的共同祖先提交, 然后根据是否存在分叉, 采用快进合并(直接移动指针)或三路合并(生成一个新的合并提交); 遇到冲突时, 需手动解决后再提交合并结果

借助于分支合并, 我们可以将一条分支上的代码整合到另一条分支上, 如果这两个分支属于不同用户, 那么这就是一个简易的协作开发的模型, 首先我们创建两个测试分支:

```bash
git branch test_branch_a
# 创建测试分支a
git branch test_branch_b
# 创建测试分支b
git branch
# 查看分支
```

![合并前查看分支状态](references/screenshots/1.07_01_合并前查看分支状态.png)

然后我们的思路是切换到分支a, 提交一次, 然后再切换到分支b, 然后再提交一次, 最后合并a,b 分支.

这里我们先创建三个文件 file_a.txt, file_b.txt, file_common.txt, 分别用于在a分支中修改, b分支中修改, a/b 分支中同时修改:

```bash
touch file_a.txt file_b.txt file_common.txt
# 新建三个文本文件
echo "edit in branch main" | tee file_a.txt | tee file_b.txt | tee file_common.txt > /dev/null
# 向三个文本文件中添加相同的内容
cat file_a.txt file_b.txt file_common.txt
# 查看他们的内容
git status
# 查看当前仓库状态
git add file_a.txt file_b.txt file_common.txt
# 三文件加入跟踪
git commit -m "first commit for file a,b,common"
# 提交暂存区的修改
git log
# 查看日志
```

![合并前的分支提交历史](references/screenshots/1.07_02_合并前的分支提交历史.png)

我们注意到 main 已经领先了 branch_a 和 branch_b, 而 a/b 分支目前没有这三个文件, 为了保持状态一致性, 我们将原有的分支删除并在最新的提交记录基础上重建分支, 注意这时候不太方便使用 git merge, 这是因为test_branch_a 和 test_branch_b 已经包含了 main 分支的最新提交, 所以执行 git merge test_branch_a/b 都会提示 Already up to date, 所以我们现在有三种解决方案:

这里实际上是教程步骤设计的一个小失误, 现实操作确实很容易产生失误

- 删除重建:

```bash
git branch -d test_branch_a
# 删除在 4174e4a的分支a,b
git branch -d test_branch_b
git branch test_branch_a
# 重新在 3885d23 建立分支 a,b
git branch test_branch_b
```

- 强制移动:

```bash
git branch -f test_branch_a 3885d23
# 将分支a和分支b强制移动到目标提交上
git branch -f test_branch_b 3885d23
```

- 快速移动:

```bash
git checkout test_branch_a
# 将main合并给分支a
git merge main
git checkout test_branch_b
# 将main合并给分支b
git merge main
```

三种方法任选其一即可

![删除并重建分支](references/screenshots/1.07_03_删除并重建分支.png)

接下来切换到 a 分支并在 file_a.txt 和 file_common.txt 中做出任意修改并提交一次, 然后切换到 b 分支并在 file_b.txt 和 file_common.txt 中做出任意修改并提交一次

```bash
git switch test_branch_a
# 切换到分支a
git log --oneline
# 查看 HEAD 指针是否指向a
echo "edit in branch a" | tee -a file_a.txt | tee -a file_common.txt > /dev/null
# 向文件 a 和 common 中添加内容
cat file_a.txt file_common.txt
# 查看文件 a 和 common
git add .
# 暂存所有更改
git commit -m "commit for file a,common"
# 提交更改
git log
# 查看日志
```

![在分支A修改并提交](references/screenshots/1.07_04_在分支A修改并提交.png)

另外一个分支也是同样的操作:

```bash
git switch test_branch_b
# 切换到分支b
git log --oneline
# 查看 HEAD 指针是否指向b
echo "edit in branch b" | tee -a file_b.txt | tee -a file_common.txt > /dev/null
# 向文件 b 和 common 中添加内容
cat file_b.txt file_common.txt
# 查看文件 b 和 common
git add .
# 暂存所有更改
git commit -m "commit for file b,common"
# 提交更改
git log
# 查看日志
```

![在分支B修改并提交](references/screenshots/1.07_05_在分支B修改并提交.png)

那么如何看见分支a的提交呢? 很简单直接加入需要查看的分支名称即可

```bash
git log test_branch_a test_branch_b  --oneline --graph
# "图形" 日志
```

提交记录的前面会有线条组合的简陋图形, 也可以使用 vscode, git graph, 等图形化的git客户端来更加直观的查看仓库的图形, 我们以后日常使用当然也是使用图形化客户端, 便于理解, 操作方便, 实际上大多数的使用场景都可以直接使用图形化鼠标点击完成, 但是即使是这样学习git命令行也是极其有必要的, 命令行的稳定, 高速, 可靠, 准确, 高性能不是图形化能达到的

![查看多分支图形日志](references/screenshots/1.07_06_查看多分支图形日志.png)

最后一步, 我们切换回主分支, 然后执行git merge 将 a/b 分支的修改合并进入主分支, 使得主分支拥有全部修改:

```bash
git switch main
# 切换回主分支
git merge test_branch_a
# 将分支 a 合并到分支 main (快速移动)
git status
# 验证合并状态
git merge test_branch_b
# 将分支 b 合并到分支 main (3路合并)
git status
# 验证合并状态 (将会产生冲突)
cat file_common.txt
# 查看冲突文件详情
```

![图形化提交历史](references/screenshots/1.07_07_图形化提交历史.png)

给大家展示一下在图形化界面中这个冲突文件是怎么样的:

![图形化处理合并冲突](references/screenshots/1.07_08_图形化处理合并冲突.png)

在图形化中我们可以点击 "采用当前更改", "采用传入的更改", "保留双方更改", "比较更改"来处理冲突, 如果没有图形化我们需要打开文件手动删除第2,4,6行文本 (相当于保留双方更改), 如果手动删除第2,3,4,6的更改表示采用传入的更改, 如果手动删除了第2,4,5,6行则表示采用当前更改, 无论如何:

第2行: git添加的, 表示冲突开始(当前更改的标识), 必须删除

第4行: git添加的, 表示分隔符, 必须删除

第6行: git添加的, 表示冲突块结束(传入的更改的标识), 必须删除

所以去掉这些标记后再根据实际情况来决定实际取舍, 最后将修改后的文件添加暂存区提交即可

![图形化冲突文件对比](references/screenshots/1.07_09_图形化冲突文件对比.png)

对应的图形日志:

![合并后的图形日志](references/screenshots/1.07_10_合并后的图形日志.png)

至此, 带有冲突的, 不带有冲突的合并结束

## 1.08 分支的合并 (git rebase)

这个小节是后面添加的, 原本只对merge进行了说明, 由于后面需要使用rebase, 所以这里添加了一个 rebase 的简单说明, 和merge放在了一起, 可以暂时跳过本小节

当然, 分支的合并还有一种办法, 叫做变基(rebase), 比如当前的HEAD指向分支a, 然后执行 git rebase b, 那么就会将 a 的提交复制一份放在b的"头顶", 就像植物嫁接一样, b 就是 "基准", 然后把 a 插到 b 上; 但如果a和b本来就是共线的, 那么git只会移动一下a->b

rebase的好处就是保持了线性性, 提交记录变得十分清晰:

```bash
# 高风险：reset --hard 会丢弃暂存区和工作区修改，执行前先保存工作
git reset --hard HEAD~1
# 把刚刚的提交撤销了
git log test_branch_a test_branch_b --oneline --graph
# 查看当前状态
git switch test_branch_b
# 切换到分支b
git rebase test_branch_a
# 变基
```

![rebase变基原理与命令](references/screenshots/1.08_01_rebase变基原理与命令.png)

我们解决一下冲突, 和上面的 merge 方式是一致的:

```bash
vim file_common.txt
# 编辑文件
cat file_common.txt
# 查看修改后的文件
git add file_common.txt
# 添加到暂存区
git status
# 查看工作区状态
git rebase --continue
# 继续变基
```

![解决rebase冲突并继续](references/screenshots/1.08_02_解决rebase冲突并继续.png)

最后我们重新查看一下:

```bash
git log test_branch_a test_branch_b --oneline --graph
# 查看提交历史
```

![rebase后的提交历史](references/screenshots/1.08_03_rebase后的提交历史.png)

关于merge和rebase会在后面的多人协作部分重点说明

## 1.09 HEAD 相对引用

为了方便的在命令行中访问历史提交, git 支持以引用的方式指定提交, 具体有三种方式:

| 符号 | 举例 | 解释 |
| --- | --- | --- |
| ^ | git checkout HEAD^ | 检出第一个父提交 |
| ~ | git checkout HEAD~ | 检出一个祖先提交 |
| @{n} | git checkout HEAD@{n} | 检出到HEAD 指针在 n 次变更前所在的位置 |

| 符号 | 举例 | 解释 |
| --- | --- | --- |
| ^n | git checkout HEAD^2 | 检出第二个父提交 (如果存在, 即本节点是合并节点) |
| ~n | git checkout HEAD~2 | 检出二层祖先提交 (往回走两步) |
| @{n} | git checkout HEAD@{2} | 检出到HEAD 指针上上次所在的位置 |

总结:

| HEAD^ | 一般用于merge产生的分岔路 |
| --- | --- |
| HEAD~ | 一般用于直路 |
| HEAD@{0} | 当前位置 |
| HEAD@{1} | 上一次位置 |
| HEAD@{2} | 上上次位置 |
| HEAD@{n} | 上n次位置 |

![HEAD相对引用](references/screenshots/1.09_01_HEAD相对引用.png)

## 1.10 仓库的组成

- 工作区(Working Directory)

是你本地磁盘上的项目文件目录, 包含可编辑的文件副本. 你在这里编写､修改､删除或新增代码.这些更改在未执行 git add 之前, 都只存在于工作区, git 认为它们是 "Modified" 或 "Untracked" 状态. 它相当于一个工作台, 用于进行日常开发活动.

- 暂存区(Staging Area / Index)

这是git 的临时缓冲区, 用于收集将被提交的变更. 当你执行 git add 时, 修改会被复制到暂存区, 处于 "Staged" 状态, 可灵活控制哪些内容包含在下一次提交中. 它帮助将工作区改动准备成有意义的快照.

- 本地仓库(Local Repository)

即 .git 目录, 存放所有提交历史､分支､标签､对象等元数据. 执行git commit 会将暂存区的内容打包为一个快照, 写入本地仓库. 你可以离线浏览､合并､回滚这些历史记录.

- 远程仓库(Remote Repository)

托管在服务器或云平台(如 GitHub､GitLab)上的"裸"仓库, 仅包含 .git 数据结构, 无工作区.用于团队协作､共享和备份. 通过 git push 上传本地提交, git pull 或 git fetch 获取远端更新.

![仓库的组成](references/diagrams/1.10_仓库的组成.png)

为什么要设定"暂存区"?

暂存区让你可以将要提交的改动分阶段组织, 在一次提交中只挑选相关内容, 而不必将工作区所有更改都打包进去. 它提供了"预览-调整-提交"的流程, 增强提交的可控性与清晰度, 提高代码管理精度和协同协作的质量.

## 1.11 文件的状态

- 未跟踪(Untracked)

文件存在于工作区, 但git 尚未开始跟踪它. 它没有被加入版本控制, 也不在暂存区. 新创建的文件默认就是未跟踪状态. 除非通过 git add 添加, 否则不会被提交.

- 已跟踪(Tracked)

文件已经被 git 管理, 包含三种子状态: 未修改､已修改和已暂存. 它们共同构成了 git 的版本控制范围, git 会监视它们的变化.

- 未修改(Unmodified)

文件自上次提交后未发生任何改变, 工作区文件与最后一次提交的版本内容一致. git 认为它是干净的, 不需要操作.

- 已修改(Modified)

文件自上次提交后发生了变化, 但尚未被加入暂存区. 意味着工作区的文件和暂存区的文件内容不同, 需要通过 git add 把修改放入暂存区.

- 已暂存(Staged)

文件的修改已经被加入暂存区, 准备提交. 暂存区保存了即将提交的快照, 执行 git commit 时, Git 会把暂存区内容提交到本地仓库.

- 已提交(Committed)

文件的修改已经被提交到本地仓库, 形成了一个历史版本. 此状态表示修改安全存储, 工作区与仓库版本一致.

![文件的状态](references/diagrams/1.11_文件的状态.png)

## 1.12 撤销一个提交

有时候我们执行 commit 后发现文件提交错误或者提交信息想要重写等等其他原因想要将刚刚的提交操作进行撤销, 撤销操作有很多种, 它们有各自的适用场景

首先我们提交一次, 然后我们尝试以各种方式撤销这个提交:

```bash
git status
# 查看工作区状态
git log --oneline
# 查看当前的历史
echo "useless file" > file_useless.txt
# 创建一个无用的文件
git add file_useless.txt
# 添加文件
git commit -m "add a useless file"
# 提交文件
git log --oneline
# 查看提交历史
```

![撤销提交前的仓库状态](references/screenshots/1.12_01_撤销提交前的仓库状态.png)

现在我们有了这样一个提交:

> ec05ce1 (HEAD -> main) add a useless file

接下来将演示用不同的方法撤销该提交

### 修正最后一次提交 (git commit --amend)

适用于:

- 用于添加遗漏文件或修改提交信息, 直接替换最近一次提交

- 被修改的提交仍只在本地仓库, 尚未推送至远程仓库

```bash
git log --oneline
# 查看提交历史
ls
# 查看工作区文件
echo "useful" > file_useful.txt
# 创建一个有用文件
git add file_useful.txt
# 添加文件
git commit --amend -m "add useful file"
# 提交文件
git log --oneline
# 查看提交日志
```

![使用amend修改提交](references/screenshots/1.12_02_使用amend修改提交.png)

注意: 如果最近的提交已经推送到远程分支, 请不要使用 git commit --amend

因为这会导致本地历史与远程历史不一致

- 如果你已经推送并执行了 git commit --amend, 你应该将这个 amend 操作进行恢复

- 已推送的提交尽量不要 amend。若确实需要重写共享历史，应先与团队协调、保存本地工作并创建备份分支；推送时优先使用 `git push --force-with-lease`，不要直接使用 `git push --force`。团队成员应先提交或 stash 本地修改，再根据团队约定执行 `git pull --rebase` 或受控的 `git reset --hard`，切勿在尚有未保存修改时直接硬重置。

如果想要将本次amend操作本身进行恢复, 请查看下一小节中的 "amend的恢复"

### 回滚本地提交 (git reset)

reset的三种方式:

```bash
git reset --soft HEAD~1
# 撤销最近一次提交, 修改保留在暂存区
git reset --mixed HEAD~1
# 撤销最近一次提交, 修改保留在工作区但从暂存区移除
git reset --hard HEAD~1
# 高风险：撤销提交并丢弃暂存区/工作区修改
```

如果执行 reset 时不加参数, 那么默认为 --mixed

现在我们模拟一个比较复杂的场景, 假如我们在重置前工作区就不是 clean 状态:

```bash
git log --oneline
# 查看日志
git status
# 查看状态
echo "dirty changes" | tee file_useless.txt | tee -a file_a.txt | tee -a file_b.txt | tee -a file_c.txt | tee -a file_d.txt > /dev/null
# 修改一些文件
git add file_useless.txt file_a.txt file_c.txt
# 添加修改
echo "dirty changes 2" >> file_useless.txt
# 再次添加修改
git status
# 查看状态
ls
# 查看文件
```

在操作前, 工作区是clean的, 操作后各个文件的状态:

- file_a.txt (已跟踪的文件, 追加了一行"dirty changes", 然后添加到暂存区)

- file_b.txt (已跟踪的文件, 追加了一行"dirty changes", 没有添加到暂存区)

- file_c.txt (未跟踪的新文件, 追加了一行"dirty changes", 然后添加到暂存区)

- file_d.txt (未跟踪的新文件, 追加了一行"dirty changes", 没有添加到暂存区)

- file_useless.txt (已跟踪的文件, 覆盖为"dirty changes", 然后添加到暂存区

追加了一行"dirty changes 2", 没有添加到暂存区)

同时即将要撤销的提交:

> ec05ce1 (HEAD -> main) add a useless file

涉及到了file_useless.txt 文件, 因此需要重点观察该文件被撤销后的状态

![reset三种撤销方式](references/screenshots/1.12_03_reset三种撤销方式.png)

- reset --soft

开始之前, 先全面查看一下当前仓库状态:

```bash
git log --oneline
# 查看当前的提交
git status
# 查看仓库状态
ls
# 查看工作区文件
for file in *.txt; do echo "=== $file ==="; cat "$file"; echo ""; done
# 打印工作区所有 txt 文件内容
git diff --cached file_a.txt file_c.txt file_useless.txt
# 查看暂存区文件
```

![reset_soft撤销提交](references/screenshots/1.12_04_reset_soft撤销提交.png)

现在执行reset --soft, 然后重新查看文件, (它会将提交对应的修改重新返回暂存区):

```bash
git reset --soft HEAD~1
# 软重置最近提交 (也可以使用HEAD@{1})
```

![reset_soft后的仓库状态](references/screenshots/1.12_05_reset_soft后的仓库状态.png)

结论: reset --soft时如果工作区内未提交的不冲突文件无论是否在暂存区内都无任何影响, 但是如果文件存在冲突如useless文件则只会影响暂存区(以最新的为准), 工作区的仍不影响

- reset --mixed (默认)

开始之前, 先全面查看一下当前仓库状态:

```bash
git log --oneline
# 查看当前的提交
git status
# 查看仓库状态
ls
# 查看工作区文件
for file in *.txt; do echo "=== $file ==="; cat "$file"; echo ""; done
# 打印工作区所有 txt 文件内容
git diff --cached file_a.txt file_c.txt file_useless.txt
# 查看暂存区文件
```

![reset_soft撤销提交](references/screenshots/1.12_04_reset_soft撤销提交.png)

现在执行reset --mixed, 然后重新查看文件, (它会将提交对应的修改重新返回工作区):

```bash
git reset --mixed HEAD~1
# 重置最近提交 (也可以使用HEAD@{1})
```

![reset_mixed撤销提交](references/screenshots/1.12_06_reset_mixed撤销提交.png)

结论: reset --mixed 会清空暂存区 (回退到工作区内), 如果文件冲突仍然以你最新的为准

- reset --hard

开始之前, 先全面查看一下当前仓库状态:

```bash
git log --oneline
# 查看当前的提交
git status
# 查看仓库状态
ls
# 查看工作区文件
for file in *.txt; do echo "=== $file ==="; cat "$file"; echo ""; done
# 打印工作区所有 txt 文件内容
git diff --cached file_a.txt file_c.txt file_useless.txt
# 查看暂存区文件
```

![reset_soft撤销提交](references/screenshots/1.12_04_reset_soft撤销提交.png)

现在执行 `reset --hard`，然后重新查看文件（暂存区和工作区修改会丢失）：

```bash
git reset --hard HEAD~1
# 硬重置最近提交 (也可以使用HEAD@{1})
```

![reset_hard撤销提交](references/screenshots/1.12_07_reset_hard撤销提交.png)

结论: reset --hard 会清空暂存区和你的工作区, 除非你的文件是新建的未被跟踪才能幸免

最后总结: 建议在工作区为 clean 时操作 reset, 以免造成不必要的丢失 (见下文git stash)

### 反向提交 (git revert)

以上两种撤销方式只适合本地仓库(或者没有推送到远程仓库)

如果想要撤销一个提交, 但是这个提交已经推送到远程仓库了, 这个时候就要使用到反向提交了

和之前的 "更新/减少" 一个提交不同, 反向提交是 "增加" 一个提交, 但是这个提交中的修改是一种反向操作, 可以恰好抵消之前的提交

这样操作的好处就是不会修改历史提交记录, 多人协作中分支的状态仍然是一致的, 不需要强制推动, 不影响后续的分支合并等需求

```bash
git log --oneline
# 查看当前的提交
git status
# 查看工作区状态
ls
# 查看工作区文件
git revert HEAD
# 执行 revert
git log --oneline
# 重新查看当前的提交
git status
# 重新查看工作区状态
ls
# 重新查看工作区文件
```

![使用revert反向提交](references/screenshots/1.12_08_使用revert反向提交.png)

git revert 不仅仅可以撤销最近的提交, 它可以撤销历史记录中任意一个或连续几个提交:

```bash
git log --oneline --graph
# 查看提交记录
git revert HEAD~3
# 撤销一个具体版本
cat file_a.txt; echo ""; cat file_b.txt; echo ""; cat file_common.txt
# 查看文件
git status
# 查看仓库状态
```

![撤销历史中的指定提交](references/screenshots/1.12_09_撤销历史中的指定提交.png)

这里需要注意的是, revert HEAD~3 的前提是你看清楚了提交的历史路径, 不是直接往前数3个提交, 比如这个test_branch_b 指向的提交实际上是一个分叉提交不能算在直线路径上

然后我们发现本次revert产生了冲突 (CONFLICT), 这是因为 HEAD~3 (3885d23) 这个提交对应的 file_a.txt, file_b.txt, file_common.txt在其后面的提交中也被修改了, HEAD~3 的取反操作是删除这三个文件 (因为这三个文件在该次提交中被首次加入), 但是后面的提交又需要有这个三个文件及相关修改, 这就是冲突的原因, 面对这种冲突, git 提供给用户的策略是:

- 手动解决冲突, 然后手动执行 git revert --continue 进入下一个提交 (如果存在)

- 放弃本次操作, 直接手动执行 git revert --abort 结束所有提交

- 跳过当前提交, 直接手动执行 git revert --skip 进入下一个提交 (如果存在)

如果想要放弃, 则很简单直接执行对应的指令即可, 无需额外操作

这里我们演示一下如何手动处理冲突并继续revert:

```bash
git rm file_a.txt file_b.txt file_common.txt
# 手动删除这些文件
git status
# 查看工作区状态
git revert --continue
# 继续revert
git log --oneline
# 查看提交日志
ls
# 查看工作区
```

![手动解决revert冲突](references/screenshots/1.12_10_手动解决revert冲突.png)

操作完成后工作区内只有 a.txt, file_useless.txt

看起来就像是刚刚新建的仓库添加了第一个文件 a.txt 并进行了第一个提交一样

而实际上revert 只会操作 3885d23 这个提交内存在的修改而已

file_useless.txt并不在这个提交内而是后来加入的, 所以该文件不会受到影响

## 1.13 "撤销" 的恢复 (git reflog)

reflog 记录 HEAD 和本地分支引用的变化，可用于找回部分误重置、误切换或误删除分支前的提交。它并不是通用撤销机制，也不能恢复未提交修改或已被垃圾回收的对象。

Git 中有一个本地引用日志 reflog，用于记录 HEAD 或分支引用的变化，包括切换分支、提交和重置等动作。reflog 条目默认保留一定期限，并受仓库配置和清理操作影响。执行：

```bash
git reflog
# 查看本地日志
```

![查看reflog引用日志](references/screenshots/1.13_01_查看reflog引用日志.png)

这条命令的每一行输出由四部分构成:

- 简写的提交哈希(如 05894b1､df25e8f)

- 引用说明：HEAD 当前指向哪个分支或处于什么状态（如 `(HEAD -> main)`、`(test_branch_b)`）。

- HEAD@{n}:n 是从当前最新状态回溯的步数,例如 HEAD@{0} 表示当前,HEAD@{1} 是上一次 HEAD 指向的地方

- 描述信息:表示执行了什么操作,例如 checkout: moving from … to …､commit､reset 等

### amend的恢复

如果 "不小心" 执行了 commit --amend 那么被替换的提交仍然可以找到从而进行恢复:

```bash
git reflog | head -5
# 查看日志前5行
git reset --hard HEAD@{1}
# 重置HEAD
git log --oneline
# 查看提交记录
git reflog | head -5
# 重新查看日志前5行
```

![恢复被amend替换的提交](references/screenshots/1.13_02_恢复被amend替换的提交.png)

### reset 的恢复

reset 操作的恢复仍然使用reset命令

这里使用 reset --soft 来举例, 其他两种 (--mixed/--hard)也同样用reset来恢复

- reset --soft 后执行 reset --soft

```bash
git log --oneline
# 查看当前提交
git reset --soft HEAD~1
# 执行 reset
git status
# 查看工作区状态
git reflog | head -3
# 查看本地日志
git reset --soft HEAD@{1}
# 回退到上一个状态 (reset 进行恢复)
git status
# 再次查看工作区状态
git log --oneline
# 查看提交
```

![恢复soft重置](references/screenshots/1.13_03_恢复soft重置.png)

- reset --soft 后执行 restore --staged 然后执行 reset --soft

不知大家是否好奇: 上一个演示中第一次reset后暂存区内有修改, 那如果我把这个修改删除了重新 reset 会发生什么事情?

```bash
git log --oneline
# 查看当前提交
git reset --soft HEAD~1
# 执行 reset
git status
# 查看工作区状态
git restore --staged file_useless.txt
# 取消暂存文件
git status
# 再次查看工作区状态
git reflog | head -3
# 查看本地日志
git reset --soft HEAD@{1}
# 回退到上一个状态 (reset 进行恢复)
git status
# 再次查看工作区状态
git log --oneline
# 查看提交
```

![恢复staged重置](references/screenshots/1.13_04_恢复staged重置.png)

第一次 reset 很好理解, 关键是第二次 reset 发生了什么?

HEAD移动到ec05ce1提交后, 仓库内是存在 file_useless.txt, 但是当前的暂存区没有这个文件, 这种情况就好像在正常情况下 (工作区clean) 用户手动删除了该文件并将该操作添加到了暂存区, 效果是一样的

如果第二次 reset --hard 那就不会有这个现象, 不过还是要慎用 reset --hard

### revert的恢复

同样的, revert 操做的恢复还是使用 reset:

```bash
git log --oneline
# 查看当前的提交状态
git reset HEAD~1
# 直接reset (默认是 --mixed)
git status
# 查看工作区状态
git restore file_useless.txt
# 恢复被删除的文件
git status
# 再次查看工作区状态
git log --oneline
# 查看提交记录
```

![恢复revert操作](references/screenshots/1.13_05_恢复revert操作.png)

这里因为 reset 没有加参数, 默认是 --mixed, 即撤销的修改会放到工作区

所以这里使用 restore 而不是 restore --staged

如果你使用了 reset --hard 则直接就恢复到了目标提交状态 (慎用)

## 1.14 自由提交 (git cherry-pick)

有时候我们需要共享分支之间的提交,但是又不想将分支进行合并(交叉),可以试一试自由提交 "cherry-pick",它可以将目标提交复制一份过来直接挂在当前HEAD上,目标提交复制过来时需要我们手动处理一下文件的冲突 (和 git merge 有点像),这个过程对于冲突的内容可以选择保留我们的内容或者保留目标提交的内容

```bash
git log --oneline --graph
# 查看提交记录
git checkout -b test_branch_c HEAD~3
# 在指定位置创建分支并签出到该分支
git log --oneline
# 查看当前HEAD的位置
git cherry-pick fbb415b df25e8f
# 分拣两个提交给HEAD
git status
# 查看工作区状态
```

![cherry_pick摘取提交](references/screenshots/1.14_01_cherry_pick摘取提交.png)

然后我们发现本次cherry-pick产生了冲突 (CONFLICT), 第一次对fbb415b分拣成功了并且自动合并了, 但是第二次对df25e8f分拣时和上一个提交共同修改了file_common.txt, 这就是冲突的原因, 面对这种冲突, git 提供给用户的策略是:

- 手动解决冲突, 然后手动执行 git cherry-pick --continue 进入下一个提交 (如果存在)

- 放弃本次操作, 直接手动执行 git cherry-pick --abort 结束所有提交

- 跳过当前提交, 直接手动执行 git cherry-pick --skip 进入下一个提交 (如果存在)

现在我们来解决一下这个冲突:

```bash
cat -n file_common.txt
# 查看冲突的文件
vim file_common.txt
# 手动解决冲突
cat -n file_common.txt
# 再次查看文件内容
git add file_common.txt
# 添加修改
git cherry-pick --continue
# 继续本次的cherry-pick
git log main test_branch_c --oneline --graph
# 查看日志
```

![解决cherry_pick冲突](references/screenshots/1.14_02_解决cherry_pick冲突.png)

## 1.15 标签的使用 (git tag)

有时候我们希望给某个提交打上一个固定的标签, 比如版本号 v1.0, v1.1, v2.0 这种

这种时候需要用到 tag:

- Annotated Tag(附注标签)

它存储附加的元数据,例如作者､日期､标签描述等

而且标签信息会被保存到 git 的对象数据库中,成为 git 的一部分

所以适合用于发布版本或记录重要里程碑

```bash
git log --oneline --graph
# 查看当前提交
git tag -a v1.0 -m "First version release" HEAD~4
# 创建一个标签
git log v1.0
# 查看标签
```

![创建附注标签](references/screenshots/1.15_01_创建附注标签.png)

- Lightweight Tag(轻量标签)

它仅仅是某个提交的引用(类似分支指针),不包含元数据或描述信息｡

```bash
git tag v2.0 HEAD~3
# 创建一个轻量标签
git show v1.0 v2.0
# 查看两种标签
git tag -n
# 查看标签列表
git log --oneline
# 查看提交记录
```

![创建轻量标签](references/screenshots/1.15_02_创建轻量标签.png)

虽然标签分为两种, 但是实际上两种都是可以使用的

他们都是一种标记可以替代提交哈希并被checkout, reset, cherry-pick等各种子命令识别

在大的版本发布时推荐使用附注标签

- 标签的共享和删除

```bash
git push origin v1.0
# 将标签推送到远程仓库
git push origin --tags
# 一次性将所有标签推送到远程仓库
git tag -d v1.0
# 删除本地标签
git push origin --delete v1.0
# 删除远程标签
```

标签是一种 "静态的" , 只有新建/删除/查询 的操作, 没有什么修改(移动,复制)等操作

有时候可能会有这样一种特殊的需要

比如 "我想距离上一个版本, 现在已经提交了多少次了?"

```bash
git log --oneline
# 查看提交记录
git describe HEAD
# 查看距离HEAD最近的一次附注标签
```

![使用describe查看版本距离](references/screenshots/1.15_03_使用describe查看版本距离.png)

```text
输出示例:   v1.0-5-gec05ce1
输出的格式:  tag-提交次数-g提交哈希
```

需要注意的是一般情况下 describe 命令只针对附注标签有效

## 1.16 充分发挥历史记录的优势作用 (单文件差异比较)

- 单个具体文件在哪些提交中被修改过?

```bash
git log -- file_common.txt
# 查看 file_common.txt 相关的历史提交
git log -p -n 2 -- file_common.txt
# 查看文件最近2次相关提交及其修改内容
```

![查看单文件提交历史](references/screenshots/1.16_01_查看单文件提交历史.png)

- 单个文件在某几个具体的修改中的差异怎么对比?

```bash
git log -p fbb415b..HEAD --oneline  -- file_common.txt
# from A to B
git diff fbb415b df25e8f file_common.txt
# B based on A
```

![比较单文件具体修改](references/screenshots/1.16_02_比较单文件具体修改.png)

- 单个文件被谁改过?

```bash
git blame file_common.txt
# 显示文件中每一行是在哪个 commit 被写入或修改的
git blame -L 1,2 file_common.txt
# 只查看第 1~2 行的修改来源
```

![使用blame追溯修改来源](references/screenshots/1.16_03_使用blame追溯修改来源.png)

## 1.17 充分发挥历史记录的优势作用 (任意差异比较)

有时候我们希望直接对比任意两个提交/分支/版本直接的全部修改, 那么可以:

```bash
git diff ec05ce1 df25e8f
# 任意两个提交
git diff --stat test_branch_a test_branch_b
# 任意两个分支
git diff --name-status  v1.0 v2.0
# 任意两个标签 (版本)
```

![任意提交分支标签差异比较](references/screenshots/1.17_01_任意提交分支标签差异比较.png)

## 1.18 充分发挥历史记录的优势作用 (自由的回溯)

现在有一种新情况：正在开发或修复 bug 时，需要临时回到历史版本。如果工作区不干净，直接 checkout 可能覆盖或丢失本地进度；Git 会在可能冲突时拒绝操作并提示。先构造一个冲突场景：

```bash
git log --oneline
# 查看当前提交日志
git checkout -b test_branch_d
# 创建并且切换到新的分支d
echo "12345" > a.txt
# 修改 a.txt
git commit -a -m "change a.txt"
# 暂存并提交一次
git switch main
# 切换回主分支
echo "67890" > a.txt
# 修改a.txt
git add a.txt
# 添加暂存区
git checkout test_branch_d
# 尝试切换回分支d
```

![工作区不干净时检出历史](references/screenshots/1.18_01_工作区不干净时检出历史.png)

上述一系列行为是为了人为构造一个冲突的情况, 实际情况下并不是任何时候git都会拒绝在工作区不是 clean 状态下的检出行为, 比如再刚刚的基础上检出到其他地方:

![创建临时分支回溯历史](references/screenshots/1.18_02_创建临时分支回溯历史.png)

分支main和分支d有各自派生的趋势, git 拒绝了这种 "横向" 检出

分支main和标签v1.0是共线关系, git允许这种 "向后" 检出到祖父提交

stash命令的基本使用:

```bash
git stash push -m "fixing bug A"
# 给 stash 起个名字, 方便管理
git stash push -k
# 保存工作区修改, 同时保留暂存区内容不动
git stash push -u
# 包含未追踪文件
git stash push -a
# 所有文件都保存 (包括 .gitignore 忽略的)
git stash list
# 列出所有的 stash 项
git stash show stash@{0}
# 查看第一个stash
git stash show -p stash@{0}
# 加上 -p 查看详细 diff
git stash apply stash@{0}
# 恢复 stash 但保留 stash 记录
git stash pop stash@{0}
# 恢复 stash 并删除该记录
git stash drop stash@{1}
# 删除指定 stash
git stash clear
# 删除所有 stash
```

![使用stash保存工作区](references/screenshots/1.18_03_使用stash保存工作区.png)

stash 的作用有很多, 你可以使用它将当前的修改移动到别的分支进行提交, 也可以临时保存方便切换其他任意版本, 处理完成了后重新切回来然后恢复工作区修改, 甚至可以当作一个临时的 "小的功能/bug分支"来使用, 掌握 stash 对灵活使用git有很大的帮助

## 1.19 充分发挥历史记录的优势作用 (工作区分身)

现在假如有一个特殊需求, 我需要同时有 v1.0 和 v2.0 的代码, 我们可以将工作区手动复制1~2份, 然后在各个工作区分别执行 git checkout

不过我们有一个更好的选择:

```bash
git worktree add ../git_test_v1 v1.0
# 在给定目录添加新的工作树
git worktree add -b feature-x ../git_test_x v2.0
# 创建新分支并 checkout
git worktree list
# 列出当前所有工作树和它们关联的分支
git worktree remove ../git_test_v1
# 从工作树中移除指定目录 (注意:只删除链接关系, 不会删除 Git 中的分支)
git worktree prune
# 清理工作树目录中已经被手动删除但还保留记录的项
git worktree lock ../git_test_x
# 锁定某个工作树, 避免意外被删除(如 prune)
git worktree unlock ../git_test_x
# 解锁工作树
```

![使用worktree添加工作树](references/screenshots/1.19_01_使用worktree添加工作树.png)

它的优势是什么?

- 不用手动管理, git 自动和所有的从仓库建立链接

- 多个 worktree 共享同一个 Git 对象库和管理元数据，可减少对象重复存储；但每个 worktree 仍有独立的工作目录和已检出文件，并非完全不占空间。

- 快速测试旧版本, 可以和新版本并列并存

需要注意的是: 同一个分支不能同时存在于多个 worktree 中

## 1.20 仓库清理 (git gc)

Git 仓库保存已提交的代码、历史、分支和对象。已提交内容通常可以恢复；但未提交的工作区修改、未跟踪文件以及仅存在于暂存区而未形成提交的内容，不能保证从 `.git` 中恢复。重要修改应先提交、stash 或另行备份。

所以 git 仓库是非常大的 (取决于工程规模), 隔一段时间清理一次是很好的习惯

git gc是 Git 的垃圾回收命令, 用于清理仓库中不再需要的对象, 优化仓库体积和性能

它主要会合并对象, 清理 dangling (悬空) 对象, 压缩对象, 删除无用的临时文件等

```bash
git gc
# 基本用法 (安全的日常维护操作)
git gc --prune=now
# 高风险：立即清理不可达对象, 避免与其他 Git 写操作并发
git gc --prune=1.day.ago
# 清理1天前的不可达对象
git gc --aggressive
# 更彻底地优化对象存储, 耗时更长
git gc --auto
# 自动判断是否需要 gc, 用于脚本或后台触发
git gc --quiet
# 静默执行, 不输出过程信息
```

![使用gc清理仓库](references/screenshots/1.20_01_使用gc清理仓库.png)

清理压缩的好处:

节省空间: 通过 delta 算法压缩相似对象如多个版本的源文件, 减少重复存储

提高性能: 建立索引, 快速查找对象, git log/checkout/fetch更快

改善传输: 整理后的 pack 文件可能减小仓库体积并降低后续传输成本，但 `git gc` 本身不是网络加速命令。

## 1.21 .gitconfig 配置文件

前文提到过, 在 ~/.gitconfig 路径下是一个全局的配置文件, 作用于所有用户仓库

还有一个局部配置文件 .git/config, 只作用于单个仓库, 配置文件的语法完全一样

```ini
[user]
    name = Your Name           # 设置用户名(提交历史中显示的作者名)
    email = your@email.com    # 设置用户邮箱(配合 GitHub/GitLab 显示头像)

[core]
    editor = nvim              # 设置默认编辑器,可改为 vim､code --wait､notepad++ 等
    autocrlf = input           # Linux/macOS 建议 input,Windows 建议 true
    pager = less -FRX          # 优化 log/diff 分页器体验(不会分页等待)
    whitespace = blank-at-eol,blank-at-eof,space-before-tab,cr-at-eol

[color]
    ui = auto                  # 自动使用颜色显示(log/status/diff)

[alias]
    st = status                # git st
    ci = commit                # git ci
    co = checkout              # git co
    br = branch                # git br
    last = log -1 HEAD         # 查看最近一次提交
    lg = log --oneline --graph --decorate --all  # 美化 log 图视图
    amend = commit --amend     # 修改最近一次提交
    d = diff                   # git d
    dc = diff --cached         # 查看暂存区变更
    type = cat-file -t         # 查看对象类型
    dump = cat-file -p         # 查看对象内容
    unstage = reset HEAD --    # git unstage <file>
    fixup = commit --fixup     # 用于 autosquash 的修复提交

[merge]
    conflictstyle = diff3      # 合并冲突时显示 base 祖先,有助理解冲突
    tool = vimdiff             # 设置合并工具(如 meld, kdiff3, vscode)

[diff]
    tool = vimdiff             # 设置差异比较工具
    mnemonicprefix = true      # 提高 merge diff 方向可读性
    algorithm = histogram      # 更聪明的 diff 算法,适合代码

[push]
    default = current          # 推送当前分支,不推所有分支
    autoSetupRemote = true     # 第一次 push 自动设置 upstream
```

```ini
[pull]
    rebase = false             # 默认使用 merge 拉取(可设置为 true 用 rebase)

[rebase]
    autosquash = true          # 使用 --fixup 时自动压缩提交

[gc]
    auto = 256                 # 当 loose 对象 >256 个时自动触发 gc
    pruneExpire = 7.days.ago   # 7 天未引用的对象将被回收
    aggressiveWindow = 250
    aggressiveDepth = 50

[log]
    date = iso                 # 日志中的日期显示格式

[credential]
    helper = cache             # 临时缓存凭证(如 GitHub Token),默认 15 分钟
# helper = store              # 长期保存,写入 ~/.git-credentials(不安全)

[init]
    defaultBranch = main       # 默认初始化为 main 分支

[fetch]
    prune = true               # 自动删除远程已删除的分支

[rerere]
    enabled = true             # 启用记录/重放 merge 冲突解决策略(重复冲突自动解决)

[commit]
    gpgsign = false            # 提交是否默认签名,可设置为 true(配合 GPG 或 SSH 签名)

[format]
    pretty = format:%C(yellow)%h%Creset %ad %Cgreen%an%Creset - %s

[i18n]
    logOutputEncoding = utf-8
    commitEncoding = utf-8     # 避免中文乱码问题(Windows 下尤为重要)

[http]
    sslVerify = true           # SSL 校验安全性,除非公司代理异常不要关闭

[status]
    showUntrackedFiles = all   # 可设置为 no 优化大型项目的状态性能
```

这个配置文件也可以使用命令行配置, 直接手动写配置文件或者使用命令行的效果是一致的:

```bash
git config --system ......
# 系统级配置文件, 作用域最大, 优先级最低
git config --global ......
# 用户级配置文件
git config --local ......
# 仓库级配置文件, 作用域最小, 优先级最高
git config --list --show-origin
# 查看所有生效的配置(含来源)
```

![查看gitconfig配置来源](references/screenshots/1.21_01_查看gitconfig配置来源.png)

## 1.22 .gitignore 配置文件

忽略文件是一个极其重要的配置文件, 可以用来配置哪些文件不参与git版本管理

Git 不会自动忽略未跟踪文件。若编译产生的 `.o`、`.i`、`.s`、`.out`、`.exe` 等文件被意外加入仓库，就会产生大量无关注释；可通过 `.gitignore` 提前排除。

```gitignore
# ====================================
#  C++ Project Git Ignore Template
#  Platform: Linux + Clang++ + CMake + VSCode
# ====================================

# === Build output ===
build/
out/
bin/
obj/
*.o
*.obj
*.a
*.so
*.dll
*.dylib
*.exe
*.out
*.run

# === Unit test outputs ===
test_*.log
test_*.out
*.gcda
*.gcno
*.gcov

# === Generated documentation ===
docs/html/
docs/latex/
*.aux
*.toc
*.pdf

# === Custom or user overrides ===
# !/include/keep_me.hpp     # 举例: 显式取消忽略特定文件
```

设置 `.gitignore` 后，匹配规则的未跟踪文件默认不会被添加。已经跟踪的文件不会因为 `.gitignore` 自动停止跟踪；如需取消跟踪，可使用 `git rm --cached <path>`。

那么假如在上述的规则下, 想添加几个特殊文件, 那么可以:

```bash
git add -f a.out
# 强制添加该文件 (a.out 是个例外)
```

如果我配置晚了, 已经有很多杂乱的文件参与git管理, 那么可以:

```bash
# 优先只移除误跟踪的路径, 例如:
git rm --cached -r build/ dist/
# 如确需全量处理, 先提交或创建备份分支, 再使用 git rm --cached -r .
git add .
# 重新添加 (会参考 .gitignore)
git commit -m "清理忽略文件"
# 提交一次清理操作
```
