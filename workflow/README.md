
# PDF转Markdown通用工作流

一个灵活、可配置的PDF批量转换为Markdown的工具。

## 功能特性

- 📝 **文本提取**: 完整提取PDF文本内容
- 📊 **表格识别**: 自动识别并格式化为Markdown表格或CSV
- 🖼️ **图片提取**: 支持提取PDF中的图片（需安装PyMuPDF）
- ⚙️ **灵活配置**: 支持YAML配置文件和命令行参数
- 📁 **目录结构**: 可选保持原目录结构
- 📋 **批量处理**: 支持多目录批量处理
- 📝 **日志记录**: 完整的处理日志

## 目录结构

```
workflow/
├── pdf2md.py          # 主程序（通用版）
├── config.yaml        # 配置文件
├── requirements.txt   # 依赖包
├── README.md         # 说明文档
├── modules/          # 模块（可选）
└── output/           # 输出目录（自动创建）
    ├── images/       # 提取的图片
    └── logs/         # 日志文件
```

## 安装依赖

```bash
pip install pdfplumber pyyaml
```

如需提取图片，额外安装：
```bash
pip install pymupdf
```

## 快速开始

### 1. 使用配置文件

编辑 `config.yaml`，然后运行：

```bash
python pdf2md.py
```

### 2. 命令行参数

```bash
# 基本使用
python pdf2md.py --input ../综述类 ../实验类 --output ./my_output

# 递归处理子目录
python pdf2md.py --input ./papers --recursive

# 跳过已存在的文件
python pdf2md.py --skip-existing

# 覆盖已存在的文件
python pdf2md.py --no-skip-existing

# 指定配置文件
python pdf2md.py --config my_config.yaml
```

## 配置文件说明 (config.yaml)

```yaml
input:
  directories:
    - "../综述类"
    - "../实验类"
  recursive: false              # 是否递归处理子目录
  file_pattern: "*.pdf"        # 文件匹配模式

output:
  base_dir: "./output"         # 输出根目录
  preserve_structure: true     # 保持原目录结构
  images_dir: "./output/images"
  logs_dir: "./logs"

processing:
  extract_text: true           # 提取文本
  extract_tables: true         # 提取表格
  extract_images: false        # 提取图片（需PyMuPDF）
  skip_existing: true          # 跳过已存在文件
  max_file_size: 50            # 最大文件大小(MB)

formatting:
  include_basic_info: true     # 包含基本信息
  table_format: "markdown"     # 表格格式: markdown, csv
  image_path_format: "relative" # 图片路径格式

logging:
  level: "INFO"                # 日志级别
  save_to_file: true           # 保存日志到文件
```

## 使用示例

### 示例1: 处理单个目录

```bash
python pdf2md.py --input ./my_pdfs --output ./converted
```

### 示例2: 递归处理多个目录

```bash
python pdf2md.py --input ./papers1 ./papers2 --recursive
```

### 示例3: 使用自定义配置

```bash
python pdf2md.py --config my_custom_config.yaml
```

## 输出格式

生成的Markdown文件结构：

```markdown
# Paper Content

---

## Basic Info

| Item | Content |
|------|---------|
| **Source** | paper.pdf |
| **Pages** | 10 |
| **Size** | 2.34 MB |

---

## Main Text

[提取的文本内容...]

---

## Tables

### Page 1 - Table 1

| Header1 | Header2 |
|---------|---------|
| Data1   | Data2   |
```

## 命令行参数完整列表

| 参数 | 简写 | 说明 |
|------|------|------|
| `--config` | `-c` | 配置文件路径 |
| `--input` | `-i` | 输入目录（可多个） |
| `--output` | `-o` | 输出目录 |
| `--recursive` | `-r` | 递归处理子目录 |
| `--skip-existing` | - | 跳过已存在文件 |
| `--no-skip-existing` | - | 不跳过已存在文件 |

## 故障排除

### 问题: 找不到模块

确保在workflow目录下运行，或使用完整路径：

```bash
cd workflow
python pdf2md.py
```

### 问题: 表格提取不完整

pdfplumber对复杂表格的支持有限。对于复杂表格，可以考虑：
1. 使用OCR工具
2. 手动调整Markdown表格

## 许可证

MIT License

