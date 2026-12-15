# GitLab 用户手册

> 从本地仓库到多人协作的完整 Git 教程

## 内容简介

本手册涵盖 Git 版本控制的三大核心主题：

- **第一节 本地仓库基本练习**：Git 安装配置、分支管理、提交撤销、标签使用、差异比较等。
- **第二节 远程仓库与多人协作**：代码托管平台、HTTPS/SSH 连接、推送拉取、MR/Issue、子模块等。
- **第三节 工作流管理**：Git Workflow 核心概念、GitLab 基于 Issue 和 Feature 的工作流。

## 阅读顺序

1. [本地仓库基本练习](01-local-repo-basics.md)
2. [远程仓库与多人协作](02-remote-collaboration.md)
3. [工作流管理](03-workflow-management.md)

## 目录结构

```text
.
├── README.md
├── CHANGELOG.md
├── LICENSE
├── 01-local-repo-basics.md
├── 02-remote-collaboration.md
├── 03-workflow-management.md
├── assets-manifest.csv          # 图片/图表来源、命名、alt、SHA-256 清单
├── examples/
│   ├── README.md
│   ├── git_test/                # 不含 .git 的干净工作区
│   └── git_test.bundle          # 含分支、标签、stash 的完整练习仓库
├── references/
│   ├── README.md
│   ├── occurrences.json           # DOCX 图片关系与正文位置索引
│   ├── screenshots/             # 文档截图，语义化命名
│   └── diagrams/                # Visio 流程图，PNG + SVG
├── sources/
│   ├── README.md
│   ├── GitLab_用户手册.docx
│   └── Git_示意图.vsdx
└── tools/
    ├── docx_to_markdown.py
    ├── validate_markdown.py
    └── coverage-exclusions.json  # 页脚元数据等非正文排除项
```

## 重新生成与校验

转换脚本会直接解析 OOXML，按文档顺序展开文本框，并避免 `mc:Choice` / `mc:Fallback` 导致的内容重复：

```bash
python tools/docx_to_markdown.py sources/GitLab_用户手册.docx \
  --output-dir build \
  --draft-dir build/draft \
  --asset-manifest assets-manifest.csv \
  --strict
```

校验 Markdown、图片引用、标题编号、代码围栏、表格和资源清单：

```bash
python tools/validate_markdown.py --repo . --report build/validation-report.md
```

## 关于本次重建

本次重建以 DOCX 为内容母版，重新整理标题层级、表格、代码块、图片顺序和 Visio 流程图，并修正原文中不够严谨的技术表述。文档与截图已做隐私脱敏，显示名统一为 `百十七`。具体变更见 [CHANGELOG.md](CHANGELOG.md)。

源文档的校验基线为：**110 个逻辑文本框、100 个逻辑表格、129 次图片出现、127 张唯一 PNG、8 张 Visio 流程图**。

Markdown 保留文档的语义结构和阅读顺序，但不复刻 Word 的 A4 分页或文本框布局。源 DOCX 与 VSDX 保留在 `sources/`，便于后续核对和再生成。

## 示例仓库

教程中的练习文件位于 `examples/`。推荐使用 bundle 克隆完整历史：

```bash
git clone examples/git_test.bundle git_test
```

## 作者与许可证

- 作者：百十七
- 原文档日期：2024/10
- 许可证：[MIT License](LICENSE)
