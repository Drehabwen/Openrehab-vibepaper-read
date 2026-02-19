
import fitz
from pathlib import Path

pdf_path = Path(r"d:\TEST\汇报\艾灸干预运动疲劳\实验类\艾灸人体实验 研究生穴位灸法对运动时机体血清CK、BLA及运动能力的影响_史曙生.pdf")

print(f"Testing PyMuPDF Markdown output on: {pdf_path.name}")

doc = fitz.open(pdf_path)

for page_num, page in enumerate(doc[:2]):
    print(f"\n--- Page {page_num + 1} ---")
    
    try:
        md_text = page.get_text("markdown")
        print(f"Markdown output available!")
        print(f"\n{md_text[:1000]}")
    except Exception as e:
        print(f"Markdown output not available: {e}")
        text = page.get_text("text")
        print(f"\nFallback to text:\n{text[:1000]}")

print("\nDone!")

