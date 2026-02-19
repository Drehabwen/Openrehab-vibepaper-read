
from pathlib import Path


class MarkdownFormatter:
    @staticmethod
    def format_table(table_data):
        if not table_data or len(table_data) == 0:
            return ""
        
        rows = []
        max_cols = 0
        for row in table_data:
            row_len = len(row)
            if row_len &gt; max_cols:
                max_cols = row_len
        
        for i in range(len(table_data)):
            row = table_data[i]
            cleaned_row = []
            for cell in row:
                if cell is not None:
                    cleaned_row.append(str(cell))
                else:
                    cleaned_row.append("")
            while len(cleaned_row) &lt; max_cols:
                cleaned_row.append("")
            row_str = "| " + " | ".join(cleaned_row) + " |"
            rows.append(row_str)
            
            if i == 0:
                sep_list = []
                for _ in range(max_cols):
                    sep_list.append("---")
                separator = "| " + " | ".join(sep_list) + " |"
                rows.append(separator)
        
        return "\n".join(rows)
    
    @staticmethod
    def format_basic_info(metadata):
        filename = metadata.get('filename', 'N/A')
        total_pages = str(metadata.get('total_pages', 'N/A'))
        info_rows = [
            "## Basic Info\n",
            "\n",
            "| Item | Content |",
            "|------|---------|",
            "| **Source** | " + filename + " |",
            "| **Pages** | " + total_pages + " |"
        ]
        return "\n".join(info_rows)
    
    @staticmethod
    def format_images(images, relative_to=None):
        if not images:
            return ""
        
        lines = ["\n## Images\n"]
        
        for img in images:
            img_path = Path(img["path"])
            img_ref = ""
            if relative_to:
                try:
                    rel_path = img_path.relative_to(relative_to)
                    img_ref = "![" + img['filename'] + "](" + str(rel_path) + ")"
                except ValueError:
                    img_ref = "![" + img['filename'] + "](" + str(img_path) + ")"
            else:
                img_ref = "![" + img['filename'] + "](" + str(img_path) + ")"
            
            lines.append("\n### Page " + str(img['page_num']) + " - Image " + str(img['img_idx']) + "\n")
            lines.append(img_ref)
        
        return "\n".join(lines)
    
    @staticmethod
    def combine_content(basic_info, text_content, tables, images, images_dir=None):
        content_parts = []
        
        content_parts.append("# Paper Content\n")
        content_parts.append("\n---\n")
        
        if basic_info:
            content_parts.append(basic_info)
            content_parts.append("\n---\n")
        
        if text_content:
            content_parts.append("## Main Text\n")
            content_parts.append(text_content)
        
        if tables:
            content_parts.append("\n---\n")
            content_parts.append("## Tables\n")
            
            for table in tables:
                content_parts.append("\n### Page " + str(table['page_num']) + " - Table " + str(table['table_idx'] + 1) + "\n")
                formatted_table = MarkdownFormatter.format_table(table['data'])
                content_parts.append(formatted_table)
        
        if images:
            content_parts.append("\n---\n")
            rel_dir = None
            if images_dir:
                rel_dir = images_dir.parent
            formatted_images = MarkdownFormatter.format_images(images, rel_dir)
            content_parts.append(formatted_images)
        
        return "\n".join(content_parts)

