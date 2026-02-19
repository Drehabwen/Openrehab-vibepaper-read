
import pdfplumber
from pathlib import Path
import logging
from datetime import datetime


class Config:
    BASE_DIR = Path(__file__).parent.parent
    SOURCE_DIR = BASE_DIR
    ZONGSHU_DIR = SOURCE_DIR / "综述类"
    SHIYAN_DIR = SOURCE_DIR / "实验类"
    
    WORKFLOW_DIR = BASE_DIR / "workflow"
    OUTPUT_DIR = WORKFLOW_DIR / "output"
    IMAGES_DIR = OUTPUT_DIR / "images"
    LOGS_DIR = WORKFLOW_DIR / "logs"
    
    OUTPUT_ZONGSHU = OUTPUT_DIR / "综述类"
    OUTPUT_SHIYAN = OUTPUT_DIR / "实验类"
    
    @classmethod
    def init_dirs(cls):
        dirs = [
            cls.OUTPUT_DIR,
            cls.IMAGES_DIR,
            cls.LOGS_DIR,
            cls.OUTPUT_ZONGSHU,
            cls.OUTPUT_SHIYAN
        ]
        for d in dirs:
            d.mkdir(parents=True, exist_ok=True)


def extract_pdf(pdf_path):
    text_content = []
    tables = []
    metadata = {}
    
    with pdfplumber.open(pdf_path) as pdf:
        metadata = {
            "filename": pdf_path.name,
            "stem": pdf_path.stem,
            "total_pages": len(pdf.pages)
        }
        
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text:
                text_content.append(text)
            
            page_tables = page.extract_tables()
            if page_tables:
                for table_idx, table in enumerate(page_tables):
                    tables.append({
                        "page_num": i + 1,
                        "table_idx": table_idx,
                        "data": table
                    })
    
    return "\n\n".join(text_content), tables, metadata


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


def combine_content(basic_info, text_content, tables):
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
            formatted_table = format_table(table['data'])
            content_parts.append(formatted_table)
    
    return "\n".join(content_parts)


def process_single_pdf(pdf_path, output_dir, logger):
    pdf_name = pdf_path.name
    
    try:
        logger.info("Processing: " + pdf_name)
        
        md_path = output_dir / (pdf_path.stem + ".md")
        
        if md_path.exists():
            logger.info("  Skipped: File exists " + md_path.name)
            return True
        
        text_content, tables, metadata = extract_pdf(pdf_path)
        basic_info = format_basic_info(metadata)
        full_content = combine_content(basic_info, text_content, tables)
        
        with open(md_path, 'w', encoding='utf-8') as f:
            f.writelines(full_content)
        
        logger.info("  Done: " + md_path.name + " (Tables: " + str(len(tables)) + ")")
        return True
        
    except Exception as e:
        logger.error("  Failed: " + pdf_name + " - " + str(e))
        return False


def process_directory(source_dir, output_dir, category, logger):
    logger.info("\n" + "="*60)
    logger.info("Processing " + category)
    logger.info("="*60)
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    pdf_files = list(source_dir.glob("*.pdf"))
    
    if not pdf_files:
        logger.warning("  No PDF files found: " + str(source_dir))
        return 0, 0
    
    logger.info("  Found " + str(len(pdf_files)) + " PDF files")
    
    success_count = 0
    fail_count = 0
    
    for pdf_file in pdf_files:
        if process_single_pdf(pdf_file, output_dir, logger):
            success_count += 1
        else:
            fail_count += 1
    
    return success_count, fail_count


def main():
    Config.init_dirs()
    
    log_file = Config.LOGS_DIR / ("conversion_" + datetime.now().strftime('%Y%m%d_%H%M%S') + ".log")
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    logger = logging.getLogger(__name__)
    logger.info("Log file: " + str(log_file))
    
    print("="*60)
    print("PDF to Markdown Workflow")
    print("="*60)
    
    total_success = 0
    total_fail = 0
    
    s, f = process_directory(Config.ZONGSHU_DIR, Config.OUTPUT_ZONGSHU, "Zongshu", logger)
    total_success += s
    total_fail += f
    
    s, f = process_directory(Config.SHIYAN_DIR, Config.OUTPUT_SHIYAN, "Shiyan", logger)
    total_success += s
    total_fail += f
    
    logger.info("\n" + "="*60)
    logger.info("Processing Summary")
    logger.info("="*60)
    logger.info("Success: " + str(total_success))
    logger.info("Failed: " + str(total_fail))
    logger.info("\nOutput directory: " + str(Config.OUTPUT_DIR))


if __name__ == "__main__":
    main()

