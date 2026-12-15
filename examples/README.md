# 示例仓库

本目录提供教程中使用的练习仓库素材：

- `git_test/`：干净的工作区快照，不包含 `.git`，可直接查看各分支对应的文件内容。
- `git_test.bundle`：包含完整提交历史、分支、标签和 stash 的 Git bundle。

克隆 bundle：

```bash
git clone git_test.bundle git_test
cd git_test
git branch -a
git tag -n
```

切换到教程示例分支：

```bash
git switch test_branch_b
```

注意：`git_test.bundle` 包含原练习仓库的历史记录和作者信息，仅用于教学演示。
