
import os
import re
from pathlib import Path
import pdfplumber

def clean_text(text):
    """清理提取的文本"""
    text = text.replace('\r', '\n')
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = text.strip()
    return text

def extract_sections(text):
    """尝试识别和格式化章节"""
    lines = text.split('\n')
    result = []
    
    for line in lines:
        line = line.strip()
        if not line:
            result.append('')
            continue
        
        if re.match(r'^[A-Z][A-Z\s]+$', line) and len(line) < 50:
            result.append(f'\n## {line}\n')
        elif re.match(r'^[0-9]+\.\s*[A-Z]', line):
            result.append(f'\n### {line}\n')
        elif re.match(r'^(Abstract|Introduction|Materials|Methods|Results|Discussion|Conclusion|References|Keywords?):?$', line, re.I):
            result.append(f'\n## {line}\n')
        else:
            if result and result[-1] and not result[-1].endswith('\n'):
                result[-1] += ' ' + line
            else:
                result.append(line)
    
    return '\n'.join(result)

def convert_pdf(pdf_path, output_dir):
    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Processing: {pdf_path.name}")
    
    with pdfplumber.open(pdf_path) as pdf:
        all_text = []
        
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text:
                all_text.append(f"--- Page {i+1} ---\n\n{text}")
        
        full_text = '\n\n'.join(all_text)
        full_text = clean_text(full_text)
        full_text = extract_sections(full_text)
        
        output_file = output_dir / (pdf_path.stem + ".md")
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(f"# {pdf_path.stem}\n\n")
            f.write(full_text)
        
        print(f"  Saved to: {output_file}")
        return output_file

def main():
    base_dir = Path(r"d:\TEST\汇报\艾灸干预运动疲劳")
    input_dirs = {
        "实验类": base_dir / "实验类",
        "综述类": base_dir / "综述类"
    }
    output_base = base_dir / "workflow" / "output_improved"
    
    for category, input_dir in input_dirs.items():
        output_dir = output_base / category
        
        pdf_files = list(input_dir.glob("*.pdf"))
        print(f"\n=== Processing {category} ({len(pdf_files)} files) ===")
        
        for pdf_path in pdf_files:
            convert_pdf(pdf_path, output_dir)
    
    print("\nAll done!")

if __name__ == "__main__":
    main()

