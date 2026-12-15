# 资产来源与使用说明

本目录保存由 `GitLab_用户手册.docx` 和 `Git_示意图.vsdx` 提取的教程资产。机器可读清单见上一级的 [`assets-manifest.csv`](../assets-manifest.csv)，DOCX 图片关系与正文位置索引见 [`occurrences.json`](occurrences.json)。

源文件 SHA-256：

- `GitLab_用户手册.docx`：`42f00e17dc5739d9c17e3c4ec1ad78ce0492264e91659679b4aaf087926e7d67`
- `Git_示意图.vsdx`：`e03cde5ea7dd34afed619cb083fec585c3c2ab9b61e3e455a8a1d23d92f1a635`

## 截图命名

- `screenshots/` 下共有 **127** 张 PNG，全部直接复制自 DOCX 的 `word/media/*.png`，字节未修改。
- 文件名格式为 `<章节号>_<章节内两位序号>_<语义名称>.png`，例如 `1.07_03_删除并重建分支.png`。
- 章节号来自 DOCX 正文中最近的编号标题；名称优先依据该图所在段落的命令、说明和操作顺序确定。
- 命名可信度记录在清单的 `notes` 字段中：`high` 表示上下文直接支持，`medium` 表示上下文较稀疏、已结合截图内容复核。当前有 8 个 `medium` 名称，详见下表。

| 源文件 | 新文件名 | 说明 |
| --- | --- | --- |
| `word/media/image12.png` | `1.07_03_删除并重建分支.png` | 删除并重建分支的命令演示 |
| `word/media/image61.png` | `2.02_06_批准后登录GitLab.png` | 注册审核通过后的登录界面 |
| `word/media/image107.png` | `2.14_10_合并完成后的提交列表.png` | MR 合并后的提交列表 |
| `word/media/image113.png` | `2.14_16_查看MR讨论串.png` | MR 讨论串与评审评论 |
| `word/media/image120.png` | `2.15_02_查看Issue列表.png` | Issue 列表 |
| `word/media/image121.png` | `2.15_03_查看Issue看板.png` | Issue 看板 |
| `word/media/image128.png` | `2.16_03_Release详情页面.png` | Release 详情页面 |
| `word/media/image131.png` | `2.17_02_查看子模块注意事项.png` | `.git/modules` 子模块说明 |

## 图表导出

`diagrams/` 下共有 **8 组**资产，每组包含同名 PNG 和 SVG：

1. `1.06_分支的形态`
2. `1.10_仓库的组成`
3. `1.11_文件的状态`
4. `2.12_同分支多人开发_merge`
5. `2.12_同分支多人开发_rebase`
6. `3.01_GitLab_Workflow_merge`
7. `3.02_GitLab_Workflow_rebase`
8. `2.17_子模块`

这些资产来自 `Git_示意图.vsdx` 的 8 个源页面，按 200 DPI 导出。PNG 尺寸均为 `2438×1753`；SVG 为可缩放矢量版本，适合在支持 SVG 的 Markdown 渲染器中使用。清单中每张 PNG 的 `notes` 同时记录对应 SVG 路径和 SHA-256。

## PNG 与 SVG 的选择

- **PNG**：兼容性最好，适合截图、复杂界面和需要保持原始像素效果的场景。
- **SVG**：适合 Visio 流程图、分支图和仓库结构图，放大或打印时边缘更清晰。
- DOCX 截图只提供 PNG，不进行矢量化或重绘，以保证来源字节可追溯。

## 来源与出现次数

- DOCX 共包含 127 个唯一 PNG 媒体文件、258 个 `a:blip` 引用。Word 的 `mc:AlternateContent` 为同一逻辑图片保留 Choice/Fallback 两份引用，因此原始引用数会翻倍。
- `assets-manifest.csv` 的 `occurrence_count` 使用**逻辑出现次数**：126 张图片各出现 1 次，`rId50` 出现 3 次，总计 **129** 次。`rId50` 的 6 个原始 `a:blip` 记录仍保留在 `notes` 的 `raw_blip_count` 和 `raw_occurrences` 中。
- `occurrences.json` 同时提供原始 `occurrences` 和去重后的 `logical_occurrences`，便于审计和 Markdown 引用核对。

## 发布前检查

截图可能包含真实用户名、邮箱、SSH 公钥、仓库地址、令牌、内部域名、头像、议题标题或其他敏感信息。公开发布或对外分享前，应对截图进行脱敏处理，并重新检查 DOCX、Markdown、清单和 SVG/PNG 中的路径与文本。

旧版 `references/imageN.png` 已移除。所有文档统一使用 `references/screenshots/` 和 `references/diagrams/` 下的语义化路径。
