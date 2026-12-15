# 工具说明

## `docx_to_markdown.py`

自定义 OOXML 转换器，专门处理本教程源文档中大量文本框、命令表格和 Visio 内嵌对象。它不使用 `python-docx` 的高层段落/表格 API，而是直接遍历 WordprocessingML：

- 只选择 `mc:Choice`，忽略重复的 `mc:Fallback`；
- 按 body XML 顺序递归展开文本框；
- 保持段落、表格、图片和流程图的相对位置；
- 将命令表转换为带语言标记的代码块；
- 将 1×1 提示表转换为引用块；
- 从 `assets-manifest.csv` 读取语义化图片路径和 alt 文本；
- 输出结构化中间 JSON 和 Markdown 草稿。

依赖：Python 3.10+、`lxml`、`Pillow`。

```bash
python tools/docx_to_markdown.py \
  sources/GitLab_用户手册.docx \
  --output-dir build \
  --asset-manifest assets-manifest.csv \
  --draft-dir build/draft \
  --strict
```

## `validate_markdown.py`

校验最终 Markdown 和资源清单，包括：

- 标题编号与层级；
- 代码围栏和命令语言标记；
- 表格列数；
- 图片路径、alt 文本和出现次数；
- 旧 `imageN.png` 引用；
- 重复段落；
- `assets-manifest.csv` 行数、SHA-256 和文件存在性；
- 127 张截图、8 张 Visio PNG 和 8 张 SVG；
- 源文档计数基线。

```bash
python tools/validate_markdown.py --repo . --report build/validation-report.md
```

两个脚本都不修改源 DOCX/VSDX，也不会自动提交或推送。
