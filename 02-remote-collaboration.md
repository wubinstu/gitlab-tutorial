# 第二节 远程仓库与多人协作

## 2.01 代码托管平台

- [GitHub](https://github.com/) (互联网公开)

GitHub是全球最流行的开源代码托管平台, 由微软运营, 支持 Git 版本控制系统; 它以开源社区活跃著称, 拥有大量高质量项目和开发者; GitHub 提供代码托管､ Issue 跟踪､ PR 合并､Actions 自动化 CI/CD 等功能, 支持团队协作和项目管理; 其开放性强, 适合构建全球化开源项目生态; GitHub 支持私有仓库与组织管理, 同时通过网页､命令行和 API 提供操作接口; 由于其强大的社区网络效应和与 VS Code 等工具的深度集成, GitHub 成为全球开发者的首选平台

- [Gitee](https://gitee.com/) (互联网公开)

Gitee(码云)是由开源中国开发并运营的国产代码托管平台, 定位为服务于中国开发者和企业用户的本地化解决方案; Gitee 支持 Git 协议, 提供开源项目托管､ 企业项目私有仓库､ CI/CD､代码审查､ Issue 管理等服务; 由于可部署私有化版本, 广泛应用于政府､ 教育和大型企事业单位; 其中文界面和国内服务器保障了访问速度和稳定性, 适合国内开发者日常使用, 也是国内开源项目集中的平台之一

- [GitLab](https://gitlab.com/) (互联网公开)

GitLab 是一个支持 DevOps 生命周期的开源代码托管平台, 核心功能包括 Git 仓库管理､ 代码审查､ CI/CD､ 容器构建､ 部署监控等, 强调"一体化开发运维平台"; GitLab 提供公有云服务和自建部署版本, 广泛用于企业内部私有化部署, 适用于安全要求高､流程完整的项目管理场景; 其 CI/CD 功能高度集成, 易于自动化构建测试流程; GitLab 也支持权限控制和审计功能,适合中大型团队或企业使用

- GitLab CE 自搭建 (内网)

开源免费, 支持内网自行搭建服务, 在本地服务器或云主机上独立部署, 广泛应用于企业､学校或组织内部, 同样提供完整的 DevOps 工具链,包括代码托管､分支管理､Merge Request 审查､权限设置､CI/CD 流水线､容器镜像仓库､项目 Wiki 等模块; 适合中小团队实现本地化的安全代码协作环境,无需依赖公网服务,满足对私密性和可控性要求较高的场景

下面我们以自搭建的开源gitlab社区版为例来说明远程git和多人协作相关内容

## 2.02 注册帐号

- 方式一

咨询 gitlab 管理员等相关人员, 提供你的邮箱等信息:

![联系管理员注册账号](references/screenshots/2.02_01_联系管理员注册账号.png)

请确保邮箱正确并且可以正常收到邮件, gitlab会自动发送注册邮件:

![接收GitLab注册邮件](references/screenshots/2.02_02_接收GitLab注册邮件.png)

- 方式二

打开gitlab网站:

![填写GitLab注册信息](references/screenshots/2.02_03_填写GitLab注册信息.png)

填写姓名(中文), 用户名(拼音或其他, 这是唯一标识), 邮箱(正常接收邮件), 密码(强密码):

![注册成功等待管理员验证](references/screenshots/2.02_04_注册成功等待管理员验证.png)

如果没有问题, 将会提示注册成功, 这时候请联系管理员通过验证, 只有通过后才能登录:

![管理员批准注册请求](references/screenshots/2.02_05_管理员批准注册请求.png)

正常情况下, 管理员会收到新的用户注册请求的邮件, 管理员需要登录后台然后做出批准:

![批准后登录GitLab](references/screenshots/2.02_06_批准后登录GitLab.png)

## 2.03 新账号的一些个性化设置

首先找到个性化设置:

![个性化设置入口](references/screenshots/2.03_01_个性化设置入口.png)

修改显示的语言:

![修改显示语言](references/screenshots/2.03_02_修改显示语言.png)

修改头像, 状态, 时区, 昵称, 邮箱等:

![修改头像和个人资料](references/screenshots/2.03_03_修改头像和个人资料.png)

重新设定密码:

![重新设定密码](references/screenshots/2.03_04_重新设定密码.png)

添加个人 RSA 非对称公钥 (怎么获取/生成请见下文 两种连接方式->SSH连接):

![添加SSH公钥](references/screenshots/2.03_05_添加SSH公钥.png)

使用密钥的好处:

- 后续拉取/推送代码在网络上是加密的, 安全性有保障

- 无需验证密码, 身份验证方便快捷

关于现代密码学中的 SSH 公钥认证：

SSH（Secure Shell）使用公钥认证时，客户端持有私钥，服务器登记对应公钥。连接过程中，客户端用私钥生成签名，服务器用公钥验证签名；私钥不会发送到服务器。认证通过后，会话流量由协商出的对称密钥加密。

RSA 算法的安全性依赖大整数分解等数学困难问题，实际使用足够长的密钥（如 2048 或 4096 位）。需要注意，公钥认证解决的是身份验证，会话保密性则由对称加密提供。

## 2.04 新建自己的远程仓库

> 编辑说明：原 DOCX 从 2.03 直接跳至 2.05；本节标题为转换时补齐的编辑规范化，不改变原文内容。

返回主界面，点击“项目”，点击“新建仓库”：

![新建空白项目](references/screenshots/2.04_01_新建空白项目.png)

点击创建空白项目, 项目的名称随便填写:

![填写项目名称并创建](references/screenshots/2.04_02_填写项目名称并创建.png)

创建完成后, 自动跳转新仓库, 一个仓库页面的基本组成如下:

![仓库页面基本组成](references/screenshots/2.04_03_仓库页面基本组成.png)

## 2.05 两种连接方式 (本地与远程之间通信)

获取两种连接其中一种:

![获取HTTPS或SSH地址](references/screenshots/2.05_01_获取HTTPS或SSH地址.png)

我们将尝试分别通过 ssh 和 https 协议和远程仓库通信

我在Windows中 D:/ 新建一个 git_test 目录, 用于存放待会儿拉取的仓库

### a) HTTPS 连接

HTTPS 是一种非常常见的连接方式, 拉取 GitHub, Gitee 上面的开源项目一般使用HTTPS

如果是自搭建的自签名证书的服务器, 可能需要额外操作:

```bash
git clone https://...
# 克隆一个仓库

# 如果自签名证书导致校验失败, 优先导入企业 CA, 不要关闭校验:
git config --global http.sslCAInfo "C:/path/to/company-ca.pem"
# 也可仅对特定 URL 配置:
git config --global http."https://...".sslCAInfo "C:/path/to/company-ca.pem"
```

![配置HTTPS证书验证](references/screenshots/2.05_02_配置HTTPS证书验证.png)

拉取成功后, 会在当前的目录下自动新建一个和仓库同名的文件夹, 项目就在该文件夹下:

![HTTPS克隆后的仓库状态](references/screenshots/2.05_03_HTTPS克隆后的仓库状态.png)

拉取完成后我们看一下这个仓库:

```bash
cd HelloWorld
# 进入项目目录
ls
# 查看项目文件
git status
# 查看工作区状态
git log --oneline
# 查看提交记录
git remote -v
# 查看关联的远程仓库及其 URL
git remote show origin
# 查看 origin(默认的名字) 的详细信息
cat .git/config
# 直接查看仓库配置文件
```

![查看HTTPS远程仓库配置](references/screenshots/2.05_04_查看HTTPS远程仓库配置.png)

提示:

`origin` 是远程仓库的默认别名，可以修改；一个本地仓库也可以关联多个远程仓库并使用不同名字。

`origin/main` 是本地维护的远程跟踪引用；`origin/HEAD` 是指向默认远程分支的符号引用。

HTTPS 既方便又麻烦, 方便指的是相对于SSH不需要做其他配置, 麻烦指的是可能每次和远程仓库交互时都需要用户名和密码, (有时不需要):

打开 控制面板->用户账户->凭据管理器->Windows凭据, 刚刚输入的帐号密码保存在这里:

![管理Windows凭据](references/screenshots/2.05_05_管理Windows凭据.png)

你可以在这里修改/删除这个用户凭据

### b) SSH 连接

如果你拉取GitHub/Gitee等开源项目居多, 偶尔操作一下自己的仓库, 那么上文中的HTTPS很合适, 而如果拉取/推送自己的仓库居多, 那么 SSH 或许是一个更好的选择

先进入 `~/.ssh` 目录（Windows 通常为 `C:\Users\<YourName>\.ssh`）查看是否存在 `id_rsa`/`id_rsa.pub` 文件；如果目录或密钥文件不存在，执行下面的 `ssh-keygen` 命令生成：

```bash
ssh-keygen -t rsa -b 4096 -C "baishiqi@example.com"
# 生成 SSH-RSA 密钥对
ls ~/.ssh/
# 查看生成的文件
cat ~/.ssh/id_rsa.pub
# 查看公钥内容
```

![检查本地SSH密钥](references/screenshots/2.05_06_检查本地SSH密钥.png)

然后登录gitlab进入个人账户的设置里, 粘贴密钥 (详见前文 新账号的一些个性化设置):

![生成SSH密钥](references/screenshots/2.05_07_生成SSH密钥.png)

然后在命令行中输入:

```bash
ssh -T ssh://git@8.8.8.8:2222
# 测试 SSH 密钥配置
```

![读取SSH公钥](references/screenshots/2.05_08_读取SSH公钥.png)

配置好密钥后, 尝试重新克隆仓库:

```bash
git clone ssh://git@8.8.8.8:2222/baishiqi/HelloWorld.git HelloWorld_2
# 克隆到新目录, 避免覆盖前面 HTTPS 克隆的 HelloWorld
cd HelloWorld_2
# 进入项目
git status
# 查看工作区状态
git log --oneline
# 查看提交日志
git remote show origin
# 查看远程
```

![SSH克隆仓库](references/screenshots/2.05_09_SSH克隆仓库.png)

### c) 两种连接方式的比较

两种连接方式的对比如下:

| 项 | HTTPS方式 | SSH方式 |
| --- | --- | --- |
| 连接地址格式 | https://... | ssh://git@... |
| 身份认证方式 | 通常需要用户名、密码或 Token（可配置凭据缓存） | 使用 SSH 密钥对，免密码登录 |
| 初次配置复杂度 | 简单, 只需账号密码 | 略复杂, 需要生成公私钥并配置在远程仓库 |
| 日常使用便捷性 | 需要频繁输入密码/Token (除非缓存) | 一次配置, 长期免密登录 |
| 安全性 | 支持加密传输，安全性取决于密码/Token 保管 | 支持公钥认证和加密传输，安全性取决于私钥保管 |
| 支持平台 | 所有平台通用 | 所有平台通用 |
| 适合团队协作 | 是 | 是 |
| 代理支持 | 容易配置 | 较为复杂 |
| 常见问题 | Token 过期, 密码错误等 | 密钥丢失, 权限不足, SSH配置错误等 |

总结:

- 新手推荐 HTTPS, 配置简单, 容易理解

- 开发者日常推荐 SSH, 频繁操作, 长期稳定免密

- CI/CD 自动化推荐SSH, 安全, 自动, 无人工交互

- 有代理需求推荐 HTTPS

- 共享帐号或者多人协作推荐 SSH, 每人配置独立密钥, 权限可控

## 2.06 将本地已有的代码托管到远程

更多的时候的情况是, 本地已经有一个项目了, 但是远程没有, 我想把本地项目托管到远程:

![在远程新建空项目](references/screenshots/2.06_01_在远程新建空项目.png)

第一步就是先去远程新建一个空项目, 完全空的:

![复制远程仓库地址](references/screenshots/2.06_02_复制远程仓库地址.png)

创建完成后, 点击复制 HTTPS/SSH 任意一种链接:

![关联远程仓库地址](references/screenshots/2.06_03_关联远程仓库地址.png)

然后我们手动将本地仓库和远程仓库进行关联:

```bash
git init -b main
# 初始化本地仓库
git remote add origin ssh://.../baishiqi/qt_stu_01.git
# 添加远程仓库
git remote show origin
# 查看添加的情况
git add .
# 添加文件到暂存区
git commit -m "init repo"
# 提交一次
git push -u origin main
# 推送提交到远程
```

![初始化并关联远程仓库](references/screenshots/2.06_04_初始化并关联远程仓库.png)

推送完成后, 重新刷新远程仓库页面:

![首次推送本地项目](references/screenshots/2.06_05_首次推送本地项目.png)

最核心的两条语句就是 git remote add 和 git push (-u), 如果你的本地项目早就已经git了, 那么只需要执行这两条语句即可

## 2.07 管理关联的远程仓库 (git remote)

```bash
git remote -v
# 列出远程仓库及其对应的 fetch/push URL
git remote add <name> <url>
# 添加远程仓库并命名
git remote remove <name>
# 删除某个远程仓库的引用
git remote rename <old> <new>
# 重命名远程仓库别名
git remote set-url <name> <new-url>
# 修改远程仓库地址 (如改为 SSH)
git remote show <name>
# 显示该远程仓库的详细信息
```

这种关联/引用关系的相关操作无非就是增删改查, add/remove/show/rename/set-url 还是比较直观的, 比如我想将 SSH 的连接方式修改为 HTTPS 的, 那么就可以使用 set-url 重新设定链接, 或者甚至可以直接再次 add 添加一个, 一个 HTTPS 的, 一个 SSH 的;

利用add也可以跨越平台, 比如我写了一个开源软件, 想分享给大家, 那么我可以同时关联推送到 gitee/github/gitlab 等

## 2.08 本地分支与远程分支的关系

- 基本概念

你会发现关联远程仓库后可能出现 "同名" 的分支, 一个本地的, 一个远程的, 他们是什么关系?

我们以 main 和 origin/main 来举例说明:

![本地分支与远程追踪分支](references/screenshots/2.08_01_本地分支与远程追踪分支.png)

| 名称 | 类型 | 存储位置 | 描述 |
| --- | --- | --- | --- |
| main | 本地分支 | .git/refs/heads/main | 本地的开发分支,可以提交､更改 |
| origin/main | 远程追踪分支 | .git/refs/remotes/origin/main | 本地对远程仓库 origin 中 main 分支最后一次同步状态的"镜像" |

origin/main 不是远程仓库里的真实分支, 而是你本地维护的一份"记录", 它记录你上一次从远程获取(git fetch)时 origin 仓库的 main 分支状态

- 跟踪关系

它们之间存在默认追踪关系:

```bash
git clone https://example.com/repo.git
# 克隆一个仓库
git branch -vv
# 查看追踪关系
* main  a1b2c3d [origin/main] commit message here
```

当你执行 git clone 时, git会:

- 创建一个本地分支 main(或master, 取决于远程默认分支)

- 将本地 main 的上游分支设置为 origin/main

执行 git branch -vv 的输出中包含[origin/main], 这说明main正在追踪origin/main

这里的“追踪分支”和“上游分支”需要区分：

- 远程跟踪分支（remote-tracking branch，如 `origin/main`）是本地引用，记录远程分支上一次同步状态。

- 上游分支（upstream）是本地分支与远程分支的配置关系，例如本地 `main` 跟踪 `origin/main`。

- 设置上游后，可以在不指定远程分支名的情况下使用 `git push` 或 `git pull`，Git 会依据配置选择目标。

那如何查看/修改这种跟踪关系?

```bash
git branch -vv
# 查看追踪关系
git branch --set-upstream-to=origin/main main
# 设定跟踪关系
git push -u origin main
# (用于第一次推送时自动设定)
git branch --unset-upstream
# 取消跟踪
```

那么如果我没有设定, 后续的git push/pull 都会提醒你:

> fatal: The current branch main has no upstream branch.
> To push the current branch and set the remote as upstream, use
>     git push --set-upstream origin main

这样的话, 后续的 git push/push 都需要明确指定远程分支:

```bash
git push origin main
# 手动指定推送到远程的main分支
git pull origin main
# 手动指定拉取于远程的main分支
```

否则就会报错

- git push/pull 对两种分支的影响

如果我执行:

```bash
git push origin
# 推送当前本地分支到远程
```

如果当前分支是 main, 并且已经设置了上游为 origin/main, 它会:

- 将本地 main 分支的提交推送到远程仓库的 main 分支

- 成功推送后, 远程仓库 main 的状态就会和你本地 main 同步

注意：

- 成功推送后，本地分支和对应的远程跟踪引用（如 `origin/main`）通常会一起更新。随后可执行 `git status` 查看本地分支与上游分支的关系。

相对的, 如果我执行:

```bash
git pull origin
# 拉取远程修改并合并到本地分支
```

其实相当于:

```bash
git fetch
# 拉取修改
git merge origin/main
# 将 origin/main 合并到 main
```

即:

- 先从远程仓库获取最新数据, 更新 origin/main(本地远程追踪分支)

- 然后把 origin/main 合并进当前本地分支 main

- 最后总结

| 项 | 本地分支 (main) | 远程追踪分支 (origin/main) |
| --- | --- | --- |
| 可否修改 | 可以提交, 修改 | 不可修改(由fetch/pull更新) |
| 数据来源 | 自己本地修改提交 | 通过 git fetch 从远程拉取 |
| 是否存在于远程仓库 | 否 | 否(只是"本地的快照") |
| 更新方式 | commit, merge, rebase | git fetch、git pull，以及成功的 git push |
| 是否用于 push | 用于推送 | 不可直接推送 |
| 是否用于 pull | 作为当前分支 | 被合并进当前分支 |

理解本地分支和远程分支的关系对git的熟练使用非常重要

## 2.09 推送关联的远程仓库 (git push)

常用的一般就是常规推送本地分支/标签, 删除远程分支/标签,

强制推送要慎用,

推送所有分支一般不用, (有些分支只是本地测试/修bug使用的, 没有必要推送)

```bash
git push <remote>
# 推送当前分支到指定远程仓库
git push <remote> <branch>
# 推送指定分支到指定远程仓库
git push -u <remote> <branch>
# 推送并设置默认的上游分支(常用于首次推送)
# 常规协作: 先 git pull --rebase, 再正常 git push
# 不要日常使用 git push --force/-f
git push --force-with-lease
# 仅在确认需要重写共享历史时使用; 它比 --force 安全, 但并非无条件安全
git push --tags
# 推送所有本地标签到远程仓库
git push <remote> :<branch>
# 删除远程分支
git push --delete <remote> <branch>
# 删除远程分支
git push --all
# 推送所有本地分支到远程
git push --mirror
# 高风险: 镜像所有 refs, 可能删除远程分支或标签; 仅用于专用镜像仓库
```

git push 常见错误及建议:

| 错误提示 | 说明 | 解决方案 |
| --- | --- | --- |
| rejected<br>(non-fast-forward) | 远程分支比本地新, 不能快进合并 | 先拉取最新修改并且合并, 然后重新推送, 比如git pull --rebase 后再推送 |
| no upstream branch | 没有设置上游分支 | git push -u origin <branch> |
| permission denied (publickey) | SSH 权限错误 | 检查 ssh-key 是否配置正确 |
| Authentication failed | HTTPS 认证失败（密码/Token 错误） | 使用有效的访问令牌（Token）或 SSH 认证 |

熟练掌握 git push 有助于将自己的代码共享给他人!

## 2.10 获取关联的远程仓库 (git fetch)

git fetch是一个只会从远程仓库获取最新对象和引用信息的 git 命令

它不会对你当前工作目录做任何更改, 也不会合并变更, 只是更新远程分支引用和相关对象

简单理解: git fetch是"下载新快照, 但不自动合并"

```bash
git fetch
# 从默认远程(通常是 origin)拉取所有分支的更新
git fetch <remote>
# 从指定远程仓库拉取所有更新
git fetch <remote> <branch>
# 拉取远程指定分支, 不更新其他分支
git fetch --all
# 拉取所有远程仓库的所有分支
git fetch --prune 或 -p
# 用于清理废弃的远程分支引用
# (本地不再保留无效的 origin/* 分支)
git fetch --tags
# 仅获取远程仓库的标签信息
git fetch origin +main
# 强制拉取远程 main 分支
# (即使存在非 fast-forward 的更新)
# 这里的符号 "+" 表示强制更新本地的 origin/main 引用(可能覆盖原本指向)
```

git fetch 注意事项:

- 不会修改工作区或当前分支, 可以放心使用

- fetch之后应该使用 git merge, git rebase 等命令来决定如何处理远程更新(如果有)

- 可以通过 git branch -r 查看远程分支, git log origin/main 查看远程提交

熟练使用 git fetch 有助于别人的最新提交!

## 2.11 获取关联的远程仓库 (git pull)

git pull是git中用于从远程仓库获取最新更改, 并将其合并到当前分支的复合命令

本质上:

git pull            ≈ git fetch + git merge（默认或 --no-rebase）

git pull --rebase   = git fetch + git rebase

```bash
git pull
# 拉取并合并当前分支设置的上游分支
git pull origin
# 拉取 origin 中与当前分支上游配置对应的引用, 并合并到当前分支
git pull origin dev
# 拉取origin/dev并合并到当前分支
git pull --rebase
# 拉取后使用rebase而不是merge合并
git pull --no-rebase
# 显式禁用 rebase,使用默认merge(有时用于覆盖配置)
git pull --ff-only
# 只允许快进合并(fast-forward)否则失败
git pull --no-commit
# 合并时不自动提交,可以手动修改合并提交内容
git pull --depth=N
# 仅拉取深度为 N 的提交(用于浅克隆)
```

git pull 常见错误及建议:

| 错误提示 | 说明 | 解决方案 |
| --- | --- | --- |
| fatal: refusing to merge unrelated histories | 没有共同祖先, 可能是地址或操作对象错误 | 先核对远程 URL 和分支; 确认确实需要合并独立历史后再使用 --allow-unrelated-histories |
| error: Your local changes would be overwritten... | 本地存在未提交更改 | 提交或 stash 后再 pull |
| non-fast-forward 错误 | 远程提交较新,不能快进合并 | 先提交或 stash 本地修改, 再使用 --rebase 或普通 merge 解决冲突 |
| Merge conflict in <file> | 拉取合并时产生冲突 | merge: 解决冲突后 git add 再 git commit; rebase: git add 后 git rebase --continue |

熟练掌握 git pull 有助于保持自己的代码处于最新状态!

## 2.12 多人在同一条分支上开发

> 多人在同一条集成分支上提交需要频繁 pull/rebase、及时处理冲突并依赖自动化测试。大型团队或需要独立审查时，通常更推荐每个任务使用独立分支和 MR；小型团队也可以采用受控的共用分支流程。

### a) git pull (merge)

假设开发者A和B在同一个分支dev上提交代码, 那么很容易出现 A 在push dev时发现远程分支(origin/dev)领先然后报错, 这时候A需要先 pull dev 合并远程和自己本地的修改后然后才能重新 push, 并且在合并修改时有冲突要先解决冲突:

![两人同分支开发：pull merge 合并](references/diagrams/2.12_同分支多人开发_merge.png)

git pull (merge) 是默认的行为, 当然也可以在 .git/config 或 ~/.gitconfig 文件中配置默认行为是 merge 还是rebase

### b) git pull (rebase)

对于相同的情况, 如果执行的是 git pull --rebase 又会不一样:

![两人同分支开发：pull rebase 变基](references/diagrams/2.12_同分支多人开发_rebase.png)

rebase 的核心要点是向把自己的提交 C4 放到一边, 直接把 origin/dev 上的 C3 拿过来放在 A/dev 的 C2 后面, 然后将 C4 挂到 C3 后面形成 C4’

这就是rebase的精髓所在

### c) merge 和 rebase 的比较

git pull (merge) 和 git pull (rebase) 各自的特点如下:

| 项 | git pull (merge) | git pull (rebase) |
| --- | --- | --- |
| 操作过程 | 获取远程分支后, 执行一次 merge | 获取远程分支后,把本地提交"挪到"远程提交之后 |
| 是否产生额外的提交 | 快进时不产生; 分叉时默认产生 merge commit | 不产生 merge commit, 但会重写本地提交哈希 |
| 提交历史是否线性 | 不线性 (出现分叉和合并) | 线性清晰(看起来像串行提交) |
| 是否改变原有提交的 hash | 不改变 | 会改变本地提交的 hash(会重写历史) |
| 是否容易出现冲突 | 可能出现冲突 | 可能出现冲突, 冲突处理稍复杂(多个提交顺序重演) |
| 多人协作冲突定位难度 | 取决于团队流程, merge commit 可保留合并上下文 | 线性历史便于阅读, 但重写后需重新同步协作者 |
| 审查(code review)是否清晰 | 应关注最终 MR diff 和提交内容 | 应关注最终 MR diff; 重写后需重新触发必要 CI |
| 是否适合公共分支(如 main) | 可用于保留合并轨迹 | 不要随意对共享分支 rebase |
| 是否适合私有分支(如 feature 分支) | 可用于需要保留合并节点的场景 | 常用于 push 前整理本地历史 |
| 推荐场景 | 团队约定保留完整合并轨迹 | 团队约定使用线性历史, 且能协调重写提交哈希 |

- 总结/建议

- 日常个人开发, 准备 push 前更新推荐使用rebase, 使历史清晰线性

- 多人协作使用公共分支(如main/dev), 推荐使用merge, 避免破坏他人提交

- 如果为了保留开发全过程和合并轨迹,	推荐使用 merge 方式拉取更新

### d) 实战演练

前面已经说明了共用分支的冲突风险，接下来通过两个本地仓库实际演示：

为了模拟团队协作，将前面的 HelloWorld 工程重新克隆为 HelloWorld_2：

现在有两个仓库 HelloWorld 和 HelloWorld_2

初始状态下, 这两个仓库状态完全一致, 但是它们的提交人身份不一样:

![准备两个本地仓库模拟协作](references/screenshots/2.12_01_准备两个本地仓库模拟协作.png)

现在我在仓库 2 中 (HelloWorld_2) 在文件 a,b,common 中添加一行:

> edit by baishiqi2

然后我提交并推送一次:

![仓库2修改并推送](references/screenshots/2.12_02_仓库2修改并推送.png)

然后我在仓库 1 中 (HelloWorld) 在文件 a,b,common 中添加一行:

> edit by baishiqi1

我们先不提交, 尝试直接 pull:

![仓库1直接拉取遇到本地修改](references/screenshots/2.12_03_仓库1直接拉取遇到本地修改.png)

是不是很熟悉? 这里就复现了前文中提到过 git pull 可能会出现的错误:

> error: Your local changes would be overwritten...

这就是在提醒你, 远程有新的提交, 本地没有同步, 而且你的修改也没提交 (易丢失)

既然如此, 那么我们提交一次(这时push肯定失败(可以尝试一下)), 直接重新 pull:

![拉取发生合并冲突](references/screenshots/2.12_04_拉取发生合并冲突.png)

报错同样很熟悉, 这里就复现了前文中提到过 git pull 可能会出现的错误:

> Merge conflict in <file>

文件中冲突的情况在 VSCode 中显示如下:

![在VSCode中查看冲突](references/screenshots/2.12_05_在VSCode中查看冲突.png)

传入的更改显示的是 6af620f, 符合仓库 2 中的提交记录

于是我们手动处理一下冲突, 然后提交一次:

![解决冲突并提交merge](references/screenshots/2.12_06_解决冲突并提交merge.png)

提示:

- 图中的合并提交信息是自动生成的, 你也可以手动指定提交信息

- 其实和前文中本地git两个分支进行merge很相似, 都是三路合并, 只不过这里参与合并的分支是 origin/dev 而不是本地的

- 到这里差不多就结束, 你可以执行 git push origin dev 将合并后的提交进行推送, 推送完成后整个流程就结束了

- 仓库 2 可以 git pull 拉取最新的修改, 如果仓库 2 又异步提交了, 那么解决推送失败和本流程是同理的

也可以先不推送, 这里我们将刚刚的合并提交进行 reset, 然后尝试 rebase:

![撤销合并后尝试rebase](references/screenshots/2.12_07_撤销合并后尝试rebase.png)

同样手动处理冲突，然后执行 `git add <冲突文件>` 和 `git rebase --continue`：

![解决冲突并完成rebase](references/screenshots/2.12_08_解决冲突并完成rebase.png)

rebase 最大的好处就是提交历史干净, 清爽, 这里很清晰的表现了

完成后，可以执行 `git push origin dev` 将变基后的提交推送上去，整个流程结束。

至于实际使用时该使用 rebase 还是 merge，前文已经做了说明，这里不再赘述。

git pull (merge) 后形成的 gitlab 仓库图形:

![merge后的GitLab仓库图形](references/screenshots/2.12_09_merge后的GitLab仓库图形.png)

git pull (rebase) 后形成的 gitlab 仓库图形:

![rebase后的GitLab仓库图形](references/screenshots/2.12_10_rebase后的GitLab仓库图形.png)

## 2.13 多人在各自专属分支上开发

我们借用上面的状态，把仓库还原到仓库 1 和仓库 2 各自提交一次、但都尚未推送的情况，然后让它们各自拥有独立分支 dev_1、dev_2，并在各自分支上提交：

![各自专属分支独立提交](references/screenshots/2.13_01_各自专属分支独立提交.png)

不报错很好理解, 因为 dev_1 和 dev_2 是独立衍化的, 互不干扰;

这样做最大的好处就是:

- 分支隔离: 每人开发空间独立, 互不打扰

- 避免 push 拒绝: 不会因为别人更新而被 git 拒绝 push

- 更易审查: MR 有 diff, 注释, 审查流程

- 控制冲突窗口: 只在 MR 合并时统一解决冲突, 集中处理

- 更好的权限管控: 可设置只有管理员才能合并到主干分支(如 dev 或 main)

当一个新的成员加入了, 应该:

```bash
git checkout -b dev_3 origin/dev
# 从主干如dev分支拉出自己的分支 dev_3
```

自己开发、暂存、提交并测试：

```bash
git add <修改的文件>
# 暂存本次功能修改
git status
# 确认暂存内容
git commit -m "完成登录模块"
# 开发完了一个新功能
git push origin dev_3
# 推送到自己的分支
```

但是如果大家都独立了, 如何共享修改呢?

答案就是接下来要说的 Merge Request

## 2.14 MR (MergeRequest)

在 gitlab MR 协作流程中:

- 假设主要分支为dev(集成开发分支), 每个人从主干上派生一个独立分支, 比如张三应该创建一个 dev_zhangsan, 其他人也是一样如 dev_1, dev_2, dev_3, ..., dev_n

- 每个人在自己独立的 dev_n 上开发并推送origin/dev_n, 当开发完成一个功能时应该创建一个 MR (origin/dev_n->origin/dev)

- 在创建每一个MR时需要指定 "指派人" 和 "审核人", 共同完成合并(包括冲突); 其中Assignee(指派人)负责主导该MR的处理, 比如解决冲突, 改进代码; Reviewers(审核人)通常是代码Owner或团队成员, 负责审核代码逻辑, 风格, 功能等

- 每一个参与MR的人在阅读了解该请求后需要做出批准/同意

- 如果 `origin/dev` 领先于自己的 `origin/dev_n`，应先切到本地 `dev_n` 分支并执行 `git fetch origin`，再按团队约定运行 `git merge origin/dev` 或 `git rebase origin/dev`。远程跟踪引用本身不是可直接提交的本地工作分支。

- 如果某人只是想获得最新代码, 不做开发, 只需同步 origin/dev (测试/运维)

常见协作场景与处理方法:

| 场景 | 处理建议 |
| --- | --- |
| 多人同时修改同一文件 | 每人及时从 dev 拉最新代码合并进自己的分支, 尽早解决冲突 |
| MR 被拒绝或要求修改 | 本地修改后继续 push 到原 MR 分支, MR会自动更新, 不必重建 |
| 合并冲突 | 尽量自己解决, 无法判断时可请 Reviewer 协助 |
| MR 太大 | 拆成多个小功能分支, 多次 MR, 避免一次合并太多 |
| 紧急修复(hotfix) | 从 main 创建 hotfix/xxx, 合并回 main 和 dev |

关于工作流相关细节, 见下文的工作流管理

接下来我们实际演示一下MR怎么操作:

先找到合并请求选择, 点击后选择 "新建合并请求":

![选择新建合并请求](references/screenshots/2.14_01_选择新建合并请求.png)

选择好源分支和目标分支后, 点击 "比较分支并继续":

![选择MR源分支和目标分支](references/screenshots/2.14_02_选择MR源分支和目标分支.png)

这里需要填写一些具体信息(标题,内容,参与成员等):

![填写MR标题和说明](references/screenshots/2.14_03_填写MR标题和说明.png)

MR的详情页面:

![MR详情与提交列表](references/screenshots/2.14_04_MR详情与提交列表.png)

合入的提交列表:

![MR文件变更列表](references/screenshots/2.14_05_MR文件变更列表.png)

合入的具体文件变更情况:

![MR文件差异详情](references/screenshots/2.14_06_MR文件差异详情.png)

准备合并:

![准备合并MR](references/screenshots/2.14_07_准备合并MR.png)

合并完成后:

![合并完成后的MR列表](references/screenshots/2.14_08_合并完成后的MR列表.png)

MR列表:

![合并完成后的仓库图形](references/screenshots/2.14_09_合并完成后的仓库图形.png)

仓库图:

![合并完成后的提交列表](references/screenshots/2.14_10_合并完成后的提交列表.png)

第一个 MR 合并完成后，仓库 2 可以将最新 dev 拉取下来，合并到自己的 dev_2，或将 dev_2 变基到 dev；也可以直接创建第二个 MR：

![第二个MR遇到冲突](references/screenshots/2.14_11_第二个MR遇到冲突.png)

这里直接MR肯定会有冲突提示:

![查看MR文件冲突](references/screenshots/2.14_12_查看MR文件冲突.png)

文件冲突查看和在线评审功能:

![在线评审MR变更](references/screenshots/2.14_13_在线评审MR变更.png)

点击上图中右上角蓝色的 "Your Review":

![提交MR评审意见](references/screenshots/2.14_14_提交MR评审意见.png)

提交评审后会在评论区生成评论:

![查看MR评审评论区](references/screenshots/2.14_15_查看MR评审评论区.png)

别人就可以看见你的评论了:

![查看MR讨论串](references/screenshots/2.14_16_查看MR讨论串.png)

接下来我们来解决文件冲突, 点击主页上的 "解决冲突":

![点击解决MR冲突](references/screenshots/2.14_17_点击解决MR冲突.png)

点击上图中下方的 "提交到源分支", 仓库图:

![提交到MR源分支](references/screenshots/2.14_18_提交到MR源分支.png)

并且MR也可以合并了:

![解决冲突后的仓库图形](references/screenshots/2.14_19_解决冲突后的仓库图形.png)

最终仓库图:

![冲突解决后完成合并](references/screenshots/2.14_20_冲突解决后完成合并.png)

最后我们在本地仓库1和仓库2执行git pull origin dev后:

![本地拉取MR合并结果](references/screenshots/2.14_21_本地拉取MR合并结果.png)

merge 会保留合并节点，历史图可能更复杂；rebase 可形成线性历史，但会重写提交哈希。应按团队约定选择，而不是把其中一种视为绝对更好。

## 2.15 议题 (Issue)

GitLab 中的 Issue 是用于跟踪任务, 缺陷或功能请求的工具, 是项目管理的重要组成部分;每个 Issue 可以记录标题, 描述, 标签, 里程碑, 负责人等信息, 支持评论和附件, 便于团队协作与沟通; 用户可以通过看板(Board)或列表视图管理Issue, 并与 Merge Request, 提交记录等关联, 形成完整的开发流程闭环, GitLab 还支持通过模板, 自动化规则和 webhook 提高 Issue 的使用效率和可追溯性

点击新建议题:

![Issue概念与列表](references/screenshots/2.15_01_Issue概念与列表.png)

填写议题的详细信息(可以在右边指定指派人, 标记, 时间等):

![查看Issue列表](references/screenshots/2.15_02_查看Issue列表.png)

议题列表:

![查看Issue看板](references/screenshots/2.15_03_查看Issue看板.png)

议题详情页面:

![Issue详情页面](references/screenshots/2.15_04_Issue详情页面.png)

和提交信息关联, 比如我的某次 commit 是为了解决某个 issue 中提到的问题:

![提交信息关联Issue](references/screenshots/2.15_05_提交信息关联Issue.png)

![MR中引用Issue](references/screenshots/2.15_06_MR中引用Issue.png)

某个议题提到了一种问题, 处理可以在提交信息中引用和关联, 还可以在MR中关联, 引用:

![使用关键词关闭Issue](references/screenshots/2.15_07_使用关键词关闭Issue.png)

GitLab 支持在提交信息或 MR 描述中引用 Issue：

| 写法 | 语义 |
| --- | --- |
| `#1` | 建立 Issue 交叉链接 |
| `Related to #1` / `See #1` / `Refs #1` | 普通引用措辞，不会自动关闭 Issue |
| `Closes #1` / `Fixes #1` / `Resolves #1` | 关闭关键词；相关提交或 MR 合入默认分支并满足项目设置时自动关闭 |

注意：关闭关键词并不只限于“合并 MR”这一种场景；具体触发行为还取决于提交/MR 的目标分支和项目设置。讨论型 Issue 推荐使用 `Related to` 或 `Refs`，只有确实希望关闭时才使用 `Closes`。

## 2.16 创建一个发行版 (Release At Tag)

发行版（Release）用于把某个 tag 与发布说明、构建产物和版本信息关联起来；产物可以是 EXE、安装包、压缩包、容器镜像或其他文件。

在 GitLab 中，Release（发行版）通常与某个 Git Tag 关联；创建前需要先有对应 Tag。

你可以直接在本地使用 git tag 创建一个附注标签并git push, 或者直接在网页端创建:

![创建Release发行版](references/screenshots/2.16_01_创建Release发行版.png)

创建一个发行版:

![Release发行版列表](references/screenshots/2.16_02_Release发行版列表.png)

发行版列表:

![Release详情页面](references/screenshots/2.16_03_Release详情页面.png)

## 2.17 子模块 (submodules)

Git 子模块（submodule）是在一个 Git 仓库中引用另一个独立仓库的机制，常用于管理依赖库或第三方代码。主仓库只记录子仓库的某个提交哈希，但工作副本仍会检出对应内容。子模块适合跨项目共享代码；克隆、更新和提交时需要注意同步。

我们编写代码时大致分为底层、驱动、库和用户逻辑代码。库往往需要共享，例如开源飞控软件的上位机和下位机都需要使用 MavLink 通信协议，可以将其制作为独立仓库，再以子模块方式引入各主仓库。这样做的好处是：

- 主仓库只记录子模块的提交指针，便于独立版本管理；但每个工作副本仍会检出子模块内容。

- 修改子模块后需要在子模块内提交并推送，再在主仓库提交新的子模块指针，其他成员更新后才能获得变化。

- 层次性好, 代码分层, 引入的库和用户代码分离

![Git 子模块关系](references/diagrams/2.17_子模块.png)

不只是通信协议，一些算法、数据结构和第三方库也需要在不同仓库中保持一致，此时子模块会很方便。例如 PX4 开源飞控就引入了大量子模块，如 jmavsim、gazebo 等模拟器。

- 在互联网上, 任意一个合适的开源仓库都可以作为你的子仓库使用, 其代表的意义是我需要使用现成的代码/功能, 我基于现有的功能进行开发

- 在内网中，将一个模块分离为独立仓库并在其他项目中引用，可以让大家使用相同的功能模块，避免同一功能出现多套不一致的实现。

常见命令如下:

注意:

- git submodule 命令应该在主仓库根目录下执行

- 如果想单独操作子仓库, 比如 git commit, 则应该 cd 进入子目录

```bash
git submodule update --init --recursive
# 克隆主仓库后首次初始化并递归更新子模块
git submodule add <repo_url> [path]
# 添加子模块
git submodule update --recursive
# 检出 .gitmodules 中配置的子模块, 默认更新到主仓库记录的提交
git submodule update --init --recursive
# 递归更新嵌套子模块
git submodule status
# 查看子模块状态
cd submodule_path
git pull origin <branch>
cd ..
git add submodule_path
git commit -m "update submodule version"
# 进入子模块目录, 手动 pull 拉取最新代码, 然后返回主仓库根目录, 根据实际需要选择将最新的修改添加/提交, 这样可以获取子模块的最新修改
git submodule deinit -f <path>
# 取消初始化子模块工作区
git rm -f <path>
# 从主仓库移除子模块记录并更新 .gitmodules
# 只有确认不再需要本地子模块历史且已备份时, 才考虑手动清理 .git/modules/<path>
git submodule set-url <submodule_path> <new_url>
# 修改子模块的远程仓库地址
git submodule set-branch --branch <branch_name> <submodule_path>
# 设置子模块默认跟踪的分支
git submodule sync
# 修改 .gitmodules 后，同步 .git/config 中子模块的 URL 等配置
```

尝试添加子模块:

![添加Git子模块](references/screenshots/2.17_01_添加Git子模块.png)

![查看子模块注意事项](references/screenshots/2.17_02_查看子模块注意事项.png)

子仓库的注意事项:

- 子模块不是"拷贝", 而是"引用"——主仓库只记录子模块某个commit哈希, 而不直接管理子模块的git历史; 所以子模块可以视为独立的git仓库, 在主仓库中被引用

- 主仓库中的 `.gitmodules` 是文本配置文件，记录子模块路径和远程地址。手动修改后，可执行 `git submodule sync` 同步本地配置，再执行 `git submodule update --init --recursive` 更新工作副本。

- 子模块目录.git文件(注意, 不是目录!)是一个指向主仓库的链接

- 主仓库的 .git/modules/<path> 存放的是真正的子模块的仓库, 其目录结构就是一个普通的 .git 仓库

- 主仓库通过记录子仓库的 commit hash 实现版本同步。子模块修改并提交后，主仓库会把新的子模块指针作为一个变更；在主仓库执行 `git add`/`git commit` 后，协作者更新主仓库并同步子模块，即可得到对应版本。

添加后的效果:

![递归克隆包含子模块的仓库](references/screenshots/2.17_03_递归克隆包含子模块的仓库.png)

提交并且推送后, 远程仓库:

![更新Git子模块](references/screenshots/2.17_04_更新Git子模块.png)

假如这时候有一个新成员想要拉取这个仓库, 应该使用:

```bash
git clone --recurse-submodules ssh://...
# 克隆主仓库并递归初始化、检出子模块
```

如果已经普通克隆，则执行 `git submodule update --init --recursive` 补齐子模块。递归克隆只处理当时记录的子模块，之后仍需按主仓库指针主动更新。

## 2.18 提交信息标准化

关于提交信息, 如果只是本地仓库, 填写格式要求不严格, 注意是将本次提交的内容说清楚就行了

而如果是团队协作, 建议按照标准化格式来填写提交信息, 举几个例子:

```text
<type>(<scope>): <description>
<body>          # 可选，详细描述变更
<footer>        # 可选，BREAKING CHANGE 或关联 issue/MR
feat(components): [dialog] Dialog can drag overflow the viewport (#15643)
feat(components): [table] add `filterClassName` props in TableColumn (#15389)
test(components): [select-v2] backspace should not delete disabled tag (#15552)
refactor(components): [drawer] use setup (#15556)
perf( runtime-core): use `apply` to avoid spreading. (#5985)
style(components): [menu] Collapse mode active color (#15343)
chore: update email link in SECURITY.md (#11632) [ci skip]
feat(auth): support OAuth2 login
Add support for OAuth2 login via GitHub and Google. This includes
redirect URI management and token refresh logic.
Closes #123
fix(memory): fix overflow in allocation table
The previous version failed on 32-bit platforms.
BREAKING CHANGE: Memory block layout has changed
```

| 提交类型 | 说明 |
| --- | --- |
| feat | 新功能 |
| fix | 修复 bug |
| docs | 文档变更(不影响代码) |
| style | 代码格式变动 (空格, 缩进等, 无逻辑变化) |
| refactor | 重构 (非功能变更, 如代码结构优化) |
| test | 添加或修改测试代码 |
| chore | 构建过程,工具相关修改(如修改lint配置) |
| perf | 性能优化 |
| build | 构建系统或依赖项相关的更改 |
| ci | CI/CD 相关变更 |
| revert | 回滚某个已提交的 commit |

如果团队使用统一的提交信息格式，有利于仓库维护、快速查找历史记录，以及理解某个提交的改动。

> **提交粒度建议：** 按功能、模块或明确的变更目的拆成可独立审查和回滚的提交。必要时可用 `git add -p` 选择相关 hunk，而不是机械地按行提交；文档修改、测试添加和代码重构也应尽量分开。
