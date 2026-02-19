
from pathlib import Path
from pdf2md_workflow import PDFProcessor, Config

pdf_path = Path("d:/TEST/汇报/艾灸干预运动疲劳/1706.pdf")
output_dir = Path("d:/TEST/汇报/艾灸干预运动疲劳/package_output")

print("=" * 60)
print("测试 pdf2md-workflow 包")
print("=" * 60)
print("PDF 文件:", pdf_path)
print("输出目录:", output_dir)

config = Config()
config.process_extractor = "pymupdf"
config.process_extract_tables = True
config.process_skip_existing = False

processor = PDFProcessor(config)

print("\n开始转换...")
success, message = processor.process_single_pdf(pdf_path, output_dir)

print("\n" + "=" * 60)
if success:
    print("✅ 转换成功!", message)
    output_file = output_dir / (pdf_path.stem + ".md")
    print("输出文件:", output_file)
else:
    print("❌ 转换失败!", message)
print("=" * 60)

