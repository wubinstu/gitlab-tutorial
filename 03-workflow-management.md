# 第三节 工作流管理 (Git WorkFlow)

Git workflow（Git 工作流）是指团队或项目在使用 Git 时所遵循的分支管理、协作开发和合并流程规范。它用于解决多开发者协作中的代码整合、测试、发布和回滚等问题。

Git Workflow 的核心概念:

| 概念 | 说明 |
| --- | --- |
| 分支 (Branch) | 在代码主线之外并行开发的独立线索, 典型用途是功能开发, 修复 Bug, 准备发布等 |
| 主分支 (Main Branch) | 通常是 main 或 master，用作产品上线的主要来源，应保持稳定 |
| 开发分支 (Develop Branch) | 集成各 feature 分支的中间分支 |
| 功能分支 (Feature Branch) | 每个功能或任务一个分支，通常由开发者独立负责 |
| 合并请求 (MR/PR) | 提交代码合并的正式流程, 通常包含 Code Review |
| 标签 (Tag) | 发布版本的标记，如 v1.0.0，可用于回溯或发布 |

注意:

- 工作流没有标准答案, 不同单位的模式可能不一样, 没有最好的, 只有合适的

- 接下来介绍一个常见的流程以作为参考

## GitLab Workflow（基于 Issue 和 Feature）

![GitLab Workflow：merge 与 rebase 分支同步方式](references/diagrams/3.01_GitLab_Workflow_merge.png)

流程:

1. 初始状态：main 存在第一个提交。通常不直接在 main 上提交代码，而是派生 dev 开发分支作为开发主干，main 作为产品版本主干。

2. 新增需求 1、需求 2：同样不直接在 dev 上提交，而是派生具体功能分支。功能 1 开发完成后，将 feature1 合并进 dev。

3. 功能 2 完成时，可以重复功能 1 的 merge 流程（分叉时产生合并节点），也可以用 rebase 方式整理本地提交历史（不产生 merge commit，但会重写提交哈希）。两种方式的最终代码内容可以一致，但提交历史不同。

4. 功能 1 和功能 2 完成后准备发布：将 dev 合并到 release 分支，并进行文档编写、功能测试等。

5. 正式发布：将 release 的修改合并到 main，同时打上标签 v1.0，标记一个产品状态。

6. 如果 main 出现 bug：通常从 main 派生 hotfix 分支修复，完成后合并回 main，并按版本规则增加小版本号或修订版本号。

7. release 和 hotfix 完成后，除了合并回 main，还应同步回 dev，避免开发主干缺失发布或修复内容（也可按团队约定从 main 合并到 dev）。

## GitLab Workflow（基于 Issue 和 Feature，不使用 rebase）

![GitLab Workflow：不使用 rebase，采用 merge](references/diagrams/3.02_GitLab_Workflow_rebase.png)

这张图使用 merge：feature2 分支先合并 dev 的修改并处理冲突，再合并回 dev；不通过 rebase 重写提交历史。

### Merge 流程适合

- 团队希望保留完整合并轨迹和合并上下文。

- 对提交历史不做强整理要求，或不想重写已共享的提交。

- 更注重协作透明度和每次变更的可追溯性。

### Rebase 流程适合

- 团队约定使用线性历史，并愿意协调提交哈希重写。

- 需要频繁同步主干，同时避免产生 merge commit。

- 能在重写后重新触发必要 CI，并确保协作者同步到新的提交历史。

如果 feature1、feature2 等功能分支由多人共同维护，可以进一步派生个人分支，例如从 feature1 创建 dev_zhangsan。张三在个人分支上开发，完成后合并回 feature1 并删除个人分支；下一个功能可再从 feature2 派生新的个人分支，重复该过程。
