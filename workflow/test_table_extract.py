
import pdfplumber
from pathlib import Path

pdf_path = Path(r"d:\TEST\汇报\艾灸干预运动疲劳\实验类\艾灸人体实验 研究生穴位灸法对运动时机体血清CK、BLA及运动能力的影响_史曙生.pdf")

print(f"Testing table extraction on: {pdf_path.name}")

with pdfplumber.open(pdf_path) as pdf:
    print(f"\nTotal pages: {len(pdf.pages)}")
    
    for page_num, page in enumerate(pdf.pages):
        print(f"\n--- Page {page_num + 1} ---")
        
        tables = page.find_tables()
        print(f"Tables found: {len(tables)}")
        
        if tables:
            for i, table in enumerate(tables):
                print(f"\n  Table {i}:")
                data = table.extract()
                if data:
                    for row in data[:3]:
                        print(f"    {row}")
        
        print("\n  Text preview:")
        text = page.extract_text()
        print(text[:500])

print("\nDone!")

