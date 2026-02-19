import pdfplumber

pdf_path = r'd:\TEST\汇报\艾灸干预运动疲劳\综述类\艾灸综述 研究生艾灸防治运动性疲劳的研究进展_许慧倩.pdf'
output_path = r'd:\TEST\汇报\艾灸干预运动疲劳\论文内容.txt'

text_content = []
with pdfplumber.open(pdf_path) as pdf:
    for i, page in enumerate(pdf.pages):
        text = page.extract_text()
        text_content.append(f"=== Page {i+1} ===\n")
        text_content.append(text if text else "[No text extracted]")
        text_content.append("\n\n")

with open(output_path, 'w', encoding='utf-8') as f:
    f.writelines(text_content)

print(f"Extracted to {output_path}")
print(f"Total pages: {len(text_content)}")
