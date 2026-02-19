
import os
import re
from pathlib import Path
import fitz
import pdfplumber

def extract_tables_with_pdfplumber(pdf_path):
    tables = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            page_tables = page.find_tables()
            for table in page_tables:
                if table:
                    tables.append({
                        "page": page_num + 1,
                        "data": table.extract()
                    })
    return tables

def clean_text(text):
    text = text.replace('\r', '\n')
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    text = re.sub(r'[^\S\n]+', ' ', text)
    return text

def remove_headers_footers(text):
    lines = text.split('\n')
    cleaned = []
    
    for line in lines:
        line = line.strip()
        if not line:
            cleaned.append('')
            continue
        
        if re.match(r'^—\s*\d+\s*—$', line):
            continue
        
        if re.match(r'^.*第\s*\d+\s*卷.*$', line) or re.match(r'^.*Vol\.\s*\d+.*$', line, re.I):
            continue
        
        if re.match(r'^.*收稿日期.*$', line) or re.match(r'^.*基金项目.*$', line) or re.match(r'^.*作者简介.*$', line):
            continue
        
        if re.match(r'^.*南京师大学报.*$', line, re.I):
            continue
        
        if re.match(r'^.*责任编辑.*$', line):
            continue
        
        cleaned.append(line)
    
    return '\n'.join(cleaned)

def format_paragraphs(text):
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
        
        if re.match(r'^\d+[．.∙]\s*[\u4e00-\u9fa5]', line) or re.match(r'^[一二三四五六七八九十]+[、．.∙]\s*', line):
            if current_paragraph:
                result.append(' '.join(current_paragraph))
                current_paragraph = []
            result.append(f'## {line}')
            continue
        
        if re.match(r'^表\s*\d+', line) or re.match(r'^图\s*\d+', line):
            if current_paragraph:
                result.append(' '.join(current_paragraph))
                current_paragraph = []
            result.append(f'\n**{line}**\n')
            continue
        
        if len(line) < 80 or line.endswith(('。', '！', '？', '；', '：', '.', '!', '?', ';', ':')):
            current_paragraph.append(line)
            if len(current_paragraph) > 3:
                result.append(' '.join(current_paragraph))
                current_paragraph = []
        else:
            current_paragraph.append(line)
    
    if current_paragraph:
        result.append(' '.join(current_paragraph))
    
    text = '\n\n'.join(result)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

def table_to_markdown(table_data):
    if not table_data or len(table_data) == 0:
        return ""
    
    md = []
    for i, row in enumerate(table_data):
        if i == 0:
            md.append('| ' + ' | '.join([str(cell) if cell else '' for cell in row]) + ' |')
            md.append('| ' + ' | '.join(['---'] * len(row)) + ' |')
        else:
            md.append('| ' + ' | '.join([str(cell) if cell else '' for cell in row]) + ' |')
    
    return '\n'.join(md)

def convert_pdf(pdf_path, output_dir):
    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Processing: {pdf_path.name}")
    
    doc = fitz.open(pdf_path)
    all_text = []
    
    for page_num, page in enumerate(doc):
        text = page.get_text("text")
        if text:
            all_text.append(text)
    
    full_text = '\n\n'.join(all_text)
    full_text = clean_text(full_text)
    full_text = remove_headers_footers(full_text)
    full_text = format_paragraphs(full_text)
    
    tables = extract_tables_with_pdfplumber(pdf_path)
    
    output_file = output_dir / (pdf_path.stem + ".md")
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(f"# {pdf_path.stem}\n\n")
        f.write(full_text)
        
        if tables:
            f.write("\n\n---\n\n")
            f.write(f"## 提取的表格\n\n")
            for i, table in enumerate(tables, 1):
                f.write(f"### 表格 {i} (第 {table['page']} 页)\n\n")
                f.write(table_to_markdown(table['data']))
                f.write("\n\n")
    
    print(f"  Saved to: {output_file}")
    return output_file

def main():
    base_dir = Path(r"d:\TEST\汇报\艾灸干预运动疲劳")
    input_dirs = {
        "实验类": base_dir / "实验类",
        "综述类": base_dir / "综述类"
    }
    output_base = base_dir / "workflow" / "output_hybrid"
    
    for category, input_dir in input_dirs.items():
        output_dir = output_base / category
        
        pdf_files = list(input_dir.glob("*.pdf"))
        print(f"\n=== Processing {category} ({len(pdf_files)} files) ===")
        
        for pdf_path in pdf_files:
            convert_pdf(pdf_path, output_dir)
    
    print("\nAll done!")

if __name__ == "__main__":
    main()

