
from pathlib import Path
import markitdown

pdf_path = Path(r"d:\TEST\汇报\艾灸干预运动疲劳\实验类\艾灸人体实验 研究生穴位灸法对运动时机体血清CK、BLA及运动能力的影响_史曙生.pdf")

print(f"Testing MarkItDown on: {pdf_path.name}")

try:
    md = markitdown.MarkItDown()
    result = md.convert(pdf_path)
    
    output_file = Path(r"d:\TEST\汇报\艾灸干预运动疲劳\workflow\output_markitdown.md")
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(result.text_content)
    
    print(f"\nSuccess! Output saved to: {output_file}")
    print(f"\nFirst 1000 chars:\n{result.text_content[:1000]}")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

