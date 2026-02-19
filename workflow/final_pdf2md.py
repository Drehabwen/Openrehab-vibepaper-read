
import os
import re
from pathlib import Path
import pdfplumber

def clean_and_format(text):
    text = text.replace('\r', '\n')
    text = re.sub(r'[ \t]+', ' ', text)
    
    lines = text.split('\n')
    result = []
    current_paragraph = []
    
    for line in lines:
        line = line.strip()
        
        if not line:
            if current_paragraph:
                result.append(' '.join(current_paragraph))
                current_paragraph = []
            result.append('')
            continue
        
        if re.match(r'^[A-Z][A-Z\s]+$', line) and len(line) < 60:
            if current_paragraph:
                result.append(' '.join(current_paragraph))
                current_paragraph = []
            result.append(f'## {line}')
            continue
        
        if re.match(r'^(Abstract|Introduction|Materials and Methods|Results|Discussion|Conclusion|References?|Keywords?):?$', line, re.I):
            if current_paragraph:
                result.append(' '.join(current_paragraph))
                current_paragraph = []
            result.append(f'## {line}')
            continue
        
        if line.endswith(('.', '!', '?', ':', ';')) or len(line) < 100:
            current_paragraph.append(line)
            if len(current_paragraph) > 2:
                result.append(' '.join(current_paragraph))
                current_paragraph = []
        else:
            current_paragraph.append(line)
    
    if current_paragraph:
        result.append(' '.join(current_paragraph))
    
    text = '\n\n'.join(result)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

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
                all_text.append(text)
        
        full_text = '\n\n'.join(all_text)
        full_text = clean_and_format(full_text)
        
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
    output_base = base_dir / "workflow" / "output_final"
    
    for category, input_dir in input_dirs.items():
        output_dir = output_base / category
        
        pdf_files = list(input_dir.glob("*.pdf"))
        print(f"\n=== Processing {category} ({len(pdf_files)} files) ===")
        
        for pdf_path in pdf_files:
            convert_pdf(pdf_path, output_dir)
    
    print("\nAll done!")

if __name__ == "__main__":
    main()

