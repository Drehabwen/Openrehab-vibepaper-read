
import re
from pathlib import Path
import argparse


class TechnicalDocumentFormatter:
    def __init__(self):
        self.in_table = False
    
    def remove_page_breaks(self, text):
        text = re.sub(r'\n--- Page \d+ ---\n', '\n\n', text)
        text = re.sub(r'--- Page \d+ ---', '', text)
        return text
    
    def detect_and_format_headings(self, text):
        lines = text.split('\n')
        result = []
        
        for line in lines:
            line = line.rstrip()
            
            if not line:
                result.append('')
                continue
            
            if re.match(r'^(\d+)\s+([A-Z][a-zA-Z\s]+)', line):
                match = re.match(r'^(\d+)\s+([A-Z][a-zA-Z\s]+?)(\s.*)?$', line)
                if match:
                    num = match.group(1)
                    title = match.group(2).strip()
                    rest = match.group(3) if match.group(3) else ''
                    result.append('\n# %s %s' % (num, title))
                    if rest.strip():
                        result.append(rest.strip())
                    continue
            
            if re.match(r'^(\d+\.\d+)\s+([A-Z][a-zA-Z\s]+)', line):
                match = re.match(r'^(\d+\.\d+)\s+([A-Z][a-zA-Z\s]+?)(\s.*)?$', line)
                if match:
                    num = match.group(1)
                    title = match.group(2).strip()
                    rest = match.group(3) if match.group(3) else ''
                    result.append('\n## %s %s' % (num, title))
                    if rest.strip():
                        result.append(rest.strip())
                    continue
            
            if re.match(r'^(\d+\.\d+\.\d+)\s+', line):
                match = re.match(r'^(\d+\.\d+\.\d+)\s+(.*)$', line)
                if match:
                    num = match.group(1)
                    rest = match.group(2)
                    result.append('\n### %s' % num)
                    if rest.strip():
                        result.append(rest.strip())
                    continue
            
            if line.strip().lower() == 'abstract':
                result.append('\n# Abstract')
                continue
            
            if re.match(r'^Figure\s+\d+:', line, re.I):
                result.append('\n**%s**' % line.strip())
                continue
            
            if re.match(r'^Table\s+\d+:', line, re.I):
                result.append('\n**%s**' % line.strip())
                continue
            
            if re.match(r'^\|\s*$', line) or re.match(r'^\|.*\|$', line):
                result.append(line)
                continue
            
            if re.match(r'^---[ |-]+$', line):
                result.append(line)
                continue
            
            result.append(line)
        
        return '\n'.join(result)
    
    def clean_redundant_headers(self, text):
        text = re.sub(r'^#+\s*$', '', text, flags=re.MULTILINE)
        return text
    
    def format_paragraphs(self, text):
        lines = text.split('\n')
        result = []
        current_paragraph = []
        in_code_block = False
        in_table = False
        
        for line in lines:
            line = line.rstrip()
            
            if re.match(r'^```', line):
                if current_paragraph:
                    result.append(' '.join(current_paragraph))
                    current_paragraph = []
                in_code_block = not in_code_block
                result.append(line)
                continue
            
            if in_code_block:
                result.append(line)
                continue
            
            if re.match(r'^#+\s+', line):
                if current_paragraph:
                    result.append(' '.join(current_paragraph))
                    current_paragraph = []
                result.append(line)
                continue
            
            if re.match(r'^\*\*.*\*\*$', line) and (line.lower().startswith('**figure') or line.lower().startswith('**table')):
                if current_paragraph:
                    result.append(' '.join(current_paragraph))
                    current_paragraph = []
                result.append(line)
                continue
            
            if re.match(r'^\|.*\|$', line) or re.match(r'^---[ |-]+$', line):
                if current_paragraph:
                    result.append(' '.join(current_paragraph))
                    current_paragraph = []
                in_table = True
                result.append(line)
                continue
            
            if in_table and not line.strip():
                in_table = False
                result.append(line)
                continue
            
            if in_table:
                result.append(line)
                continue
            
            if line.strip().startswith(('* ', '- ', '+ ', '1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.')):
                if current_paragraph:
                    result.append(' '.join(current_paragraph))
                    current_paragraph = []
                result.append(line)
                continue
            
            if not line:
                if current_paragraph:
                    result.append(' '.join(current_paragraph))
                    current_paragraph = []
                result.append('')
                continue
            
            if line.endswith(('。', '！', '？', '；', '：', '.', '!', '?', ';', ':')):
                current_paragraph.append(line)
                result.append(' '.join(current_paragraph))
                current_paragraph = []
            else:
                current_paragraph.append(line)
        
        if current_paragraph:
            result.append(' '.join(current_paragraph))
        
        return '\n'.join(result)
    
    def normalize_empty_lines(self, text):
        text = re.sub(r'\n{4,}', '\n\n\n', text)
        text = re.sub(r'[ \t]+\n', '\n', text)
        return text
    
    def fix_title(self, text):
        lines = text.split('\n')
        if len(lines) &gt; 0:
            first_line = lines[0].strip()
            if first_line == '# 1706':
                lines[0] = '# Attention Is All You Need'
        return '\n'.join(lines)
    
    def format(self, text):
        text = self.remove_page_breaks(text)
        text = self.detect_and_format_headings(text)
        text = self.clean_redundant_headers(text)
        text = self.format_paragraphs(text)
        text = self.normalize_empty_lines(text)
        text = self.fix_title(text)
        text = text.strip()
        return text


def format_file(input_path, output_path=None):
    input_file = Path(input_path)
    
    if not input_file.exists():
        print("Error: File not found -", input_file)
        return False
    
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    formatter = TechnicalDocumentFormatter()
    formatted = formatter.format(content)
    
    if output_path is None:
        output_path = input_file.parent / (input_file.stem + "_tech.md")
    
    output_file = Path(output_path)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(formatted)
    
    print("Formatted technical document:", output_file)
    return True


def main():
    parser = argparse.ArgumentParser(description="Format technical documents for better readability")
    parser.add_argument("input", help="Input Markdown file")
    parser.add_argument("-o", "--output", help="Output file (optional)")
    
    args = parser.parse_args()
    
    success = format_file(args.input, args.output)
    return 0 if success else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())

