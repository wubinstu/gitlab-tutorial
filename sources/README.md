# 源文件

本目录保留 Markdown 教程的原始素材，便于核对和重新生成：

- `GitLab_用户手册.docx`：教程主文档。原文大量内容位于 Word 文本框中，转换脚本会按 OOXML 顺序展开文本框，并去除 `mc:AlternateContent` 的重复 Fallback。
- `Git_示意图.vsdx`：文档中 8 张 Visio 流程图的源文件。导出图位于 `references/diagrams/`。

Markdown 版本追求语义结构和阅读体验，不复刻 Word 的 A4 分页或文本框位置。重新生成时请运行：

```bash
python tools/docx_to_markdown.py \
  --input sources/GitLab_用户手册.docx \
  --output build/draft \
  --intermediate build/intermediate.json \
  --asset-manifest assets-manifest.csv
```

源文档约 54 MB。若仓库体积或克隆速度成为问题，可改用 Git LFS 管理，或将源文件移至 Release 附件。
