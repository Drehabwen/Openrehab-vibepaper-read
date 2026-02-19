
import re
from pathlib import Path
import argparse


class MarkdownFormatter:
    def __init__(self):
        pass
    
    def clean_empty_lines(self, text):
        text = re.sub(r'\n{4,}', '\n\n\n', text)
        text = re.sub(r'[ \t]+\n', '\n', text)
        return text
    
    def fix_headings(self, text):
        lines = text.split('\n')
        result = []
        
        for line in lines:
            line = line.rstrip()
            
            if re.match(r'^#{1,6}\s*$', line):
                continue
            
            if re.match(r'^#{1,6}', line) and not re.match(r'^#{1,6}\s+', line):
                match = re.match(r'^(#{1,6})(.*)$', line)
                if match:
                    line = match.group(1) + ' ' + match.group(2).lstrip()
            
            result.append(line)
        
        return '\n'.join(result)
    
    def format_paragraphs(self, text):
        lines = text.split('\n')
        result = []
        current_paragraph = []
        
        for line in lines:
            line = line.rstrip()
            
            if re.match(r'^#{1,6}\s+', line) or re.match(r'^---+\s*$', line):
                if current_paragraph:
                    result.append(' '.join(current_paragraph))
                    current_paragraph = []
                result.append(line)
                continue
            
            if re.match(r'^\|.*\|$', line) or re.match(r'^---[ |-]+$', line):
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
            
            if line.strip().startswith(('* ', '- ', '+ ', '1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.')):
                if current_paragraph:
                    result.append(' '.join(current_paragraph))
                    current_paragraph = []
                result.append(line)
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
    
    def format_tables(self, text):
        return text
    
    def format(self, text):
        text = self.clean_empty_lines(text)
        text = self.fix_headings(text)
        text = self.format_paragraphs(text)
        text = self.clean_empty_lines(text)
        return text


def format_file(input_path, output_path=None):
    input_file = Path(input_path)
    
    if not input_file.exists():
        print("Error: File not found -", input_file)
        return False
    
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    formatter = MarkdownFormatter()
    formatted = formatter.format(content)
    
    if output_path is None:
        output_path = input_file.parent / (input_file.stem + "_formatted.md")
    
    output_file = Path(output_path)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(formatted)
    
    print("Formatted:", output_file)
    return True


def main():
    parser = argparse.ArgumentParser(description="Format Markdown files for better readability")
    parser.add_argument("input", help="Input Markdown file")
    parser.add_argument("-o", "--output", help="Output file (optional)")
    
    args = parser.parse_args()
    
    success = format_file(args.input, args.output)
    return 0 if success else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())

