import pdfplumber
from pathlib import Path
import logging
from datetime import datetime


def extract_pdf(pdf_path):
    text_content = []
    tables = []
    
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text:
                text_content.append(text)
            
            page_tables = page.extract_tables()
            if page_tables:
                for table_idx, table in enumerate(page_tables):
                    tables.append({
                        'page_num': i + 1,
                        'table_idx': table_idx,
                        'data': table
                    })
    
    return '\n\n'.join(text_content), tables


def format_table(table_data):
    if not table_data or len(table_data) == 0:
        return ''
    
    rows = []
    max_cols = 0
    for row in table_data:
        row_len = len(row)
        if row_len > max_cols:
            max_cols = row_len
    
    for i in range(len(table_data)):
        row = table_data[i]
        cleaned_row = []
        for cell in row:
            if cell is not None:
                cleaned_row.append(str(cell))
            else:
                cleaned_row.append('')
        while len(cleaned_row) < max_cols:
            cleaned_row.append('')
        row_str = '| ' + ' | '.join(cleaned_row) + ' |'
        rows.append(row_str)
        
        if i == 0:
            sep_list = []
            for _ in range(max_cols):
                sep_list.append('---')
            separator = '| ' + ' | '.join(sep_list) + ' |'
            rows.append(separator)
    
    return '\n'.join(rows)


def main():
    base_dir = Path(__file__).parent.parent
    zongshu_dir = base_dir / '综述类'
    output_dir = base_dir / 'workflow' / 'output' / '综述类'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    pdf_files = list(zongshu_dir.glob('*.pdf'))
    
    print('='*60)
    print('PDF to Markdown')
    print('='*60)
    print('Found', len(pdf_files), 'PDF files')
    
    for pdf_path in pdf_files:
        print('Processing:', pdf_path.name)
        md_path = output_dir / (pdf_path.stem + '.md')
        
        text_content, tables = extract_pdf(pdf_path)
        
        full_content = [
            '# Paper Content\n',
            '\n---\n',
            '## Basic Info\n',
            '\n',
            '| Item | Content |',
            '|------|---------|',
            '| **Source** | ' + pdf_path.name + ' |',
            '\n---\n',
            '## Main Text\n',
            text_content
        ]
        
        if tables:
            full_content.append('\n---\n')
            full_content.append('## Tables\n')
            for table in tables:
                full_content.append('\n### Page ' + str(table['page_num']) + ' - Table ' + str(table['table_idx'] + 1) + '\n')
                full_content.append(format_table(table['data']))
        
        with open(md_path, 'w', encoding='utf-8') as f:
            f.writelines(full_content)
        
        print('  Done:', md_path.name)
    
    print('\nOutput:', str(output_dir))


if __name__ == '__main__':
    main()
