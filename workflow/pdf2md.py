
import pdfplumber
from pathlib import Path
import logging
from datetime import datetime
import argparse
import yaml


class ConfigManager:
    def __init__(self, config_path=None):
        self.config = self._get_default_config()
        if config_path:
            self._load_config(config_path)
    
    def _get_default_config(self):
        return {
            "input": {
                "directories": [],
                "recursive": False,
                "file_pattern": "*.pdf"
            },
            "output": {
                "base_dir": "./output",
                "preserve_structure": True,
                "images_dir": "./output/images",
                "logs_dir": "./logs"
            },
            "processing": {
                "extract_text": True,
                "extract_tables": True,
                "extract_images": False,
                "skip_existing": True,
                "max_file_size": 50
            },
            "formatting": {
                "include_basic_info": True,
                "table_format": "markdown",
                "image_path_format": "relative"
            },
            "logging": {
                "level": "INFO",
                "format": "%(asctime)s - %(levelname)s - %(message)s",
                "save_to_file": True
            }
        }
    
    def _load_config(self, config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                user_config = yaml.safe_load(f)
                self._merge_config(user_config)
        except Exception as e:
            print(f"Warning: Failed to load config file: {e}")
    
    def _merge_config(self, user_config):
        def update_dict(d, u):
            for k, v in u.items():
                if isinstance(v, dict) and k in d:
                    update_dict(d[k], v)
                else:
                    d[k] = v
        update_dict(self.config, user_config)
    
    def get(self, key, default=None):
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value


class PDFExtractor:
    def __init__(self, pdf_path):
        self.pdf_path = Path(pdf_path)
    
    def extract(self, extract_text=True, extract_tables=True):
        result = {
            "text": "",
            "tables": [],
            "metadata": {}
        }
        
        with pdfplumber.open(self.pdf_path) as pdf:
            result["metadata"] = {
                "filename": self.pdf_path.name,
                "stem": self.pdf_path.stem,
                "total_pages": len(pdf.pages),
                "file_size": self.pdf_path.stat().st_size / (1024 * 1024)
            }
            
            text_parts = []
            for i, page in enumerate(pdf.pages):
                if extract_text:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
                
                if extract_tables:
                    page_tables = page.extract_tables()
                    if page_tables:
                        for table_idx, table in enumerate(page_tables):
                            result["tables"].append({
                                "page_num": i + 1,
                                "table_idx": table_idx,
                                "data": table
                            })
            
            result["text"] = "\n\n".join(text_parts)
        
        return result


class MarkdownFormatter:
    @staticmethod
    def format_table(table_data, table_format="markdown"):
        if not table_data or len(table_data) == 0:
            return ""
        
        if table_format == "csv":
            rows = []
            for row in table_data:
                cleaned = [str(cell) if cell is not None else "" for cell in row]
                rows.append(",".join(cleaned))
            return "\n".join(rows)
        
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
        info_rows = [
            "## Basic Info\n",
            "\n",
            "| Item | Content |",
            "|------|---------|",
            "| **Source** | " + metadata.get('filename', 'N/A') + " |",
            "| **Pages** | " + str(metadata.get('total_pages', 'N/A')) + " |",
            "| **Size** | " + f"{metadata.get('file_size', 0):.2f} MB |"
        ]
        return "\n".join(info_rows)
    
    @staticmethod
    def combine_content(basic_info, text_content, tables, table_format="markdown"):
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
                formatted_table = MarkdownFormatter.format_table(table['data'], table_format)
                content_parts.append(formatted_table)
        
        return "\n".join(content_parts)


class BatchProcessor:
    def __init__(self, config):
        self.config = config
        self.logger = self._setup_logger()
        self.stats = {
            "total": 0,
            "success": 0,
            "failed": 0,
            "skipped": 0
        }
        self._init_dirs()
    
    def _setup_logger(self):
        logger = logging.getLogger("pdf2md")
        log_level = getattr(logging, self.config.get("logging.level", "INFO"))
        logger.setLevel(log_level)
        
        formatter = logging.Formatter(self.config.get("logging.format", "%(asctime)s - %(levelname)s - %(message)s"))
        
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        if self.config.get("logging.save_to_file", True):
            logs_dir = Path(self.config.get("output.logs_dir", "./logs"))
            logs_dir.mkdir(parents=True, exist_ok=True)
            log_file = logs_dir / ("conversion_" + datetime.now().strftime('%Y%m%d_%H%M%S') + ".log")
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
            logger.info("Log file: " + str(log_file))
        
        return logger
    
    def _init_dirs(self):
        output_dir = Path(self.config.get("output.base_dir", "./output"))
        output_dir.mkdir(parents=True, exist_ok=True)
        
        images_dir = Path(self.config.get("output.images_dir", "./output/images"))
        images_dir.mkdir(parents=True, exist_ok=True)
    
    def find_pdf_files(self):
        pdf_files = []
        directories = self.config.get("input.directories", [])
        recursive = self.config.get("input.recursive", False)
        file_pattern = self.config.get("input.file_pattern", "*.pdf")
        
        for dir_path in directories:
            dir_path = Path(dir_path)
            if not dir_path.exists():
                self.logger.warning("Directory not found: " + str(dir_path))
                continue
            
            if recursive:
                files = dir_path.rglob(file_pattern)
            else:
                files = dir_path.glob(file_pattern)
            
            pdf_files.extend(files)
        
        return pdf_files
    
    def process_file(self, pdf_path):
        pdf_name = pdf_path.name
        self.stats["total"] += 1
        
        try:
            self.logger.info("Processing: " + pdf_name)
            
            output_dir = Path(self.config.get("output.base_dir", "./output"))
            preserve_structure = self.config.get("output.preserve_structure", True)
            
            if preserve_structure:
                base_input_dirs = [Path(d) for d in self.config.get("input.directories", [])]
                rel_path = None
                for base_dir in base_input_dirs:
                    try:
                        rel_path = pdf_path.relative_to(base_dir.parent)
                        break
                    except ValueError:
                        continue
                
                if rel_path:
                    output_path = output_dir / rel_path.parent
                else:
                    output_path = output_dir
            else:
                output_path = output_dir
            
            output_path.mkdir(parents=True, exist_ok=True)
            md_path = output_path / (pdf_path.stem + ".md")
            
            if self.config.get("processing.skip_existing", True) and md_path.exists():
                self.logger.info("  Skipped: File exists")
                self.stats["skipped"] += 1
                return True
            
            extractor = PDFExtractor(pdf_path)
            extract_result = extractor.extract(
                extract_text=self.config.get("processing.extract_text", True),
                extract_tables=self.config.get("processing.extract_tables", True)
            )
            
            basic_info = ""
            if self.config.get("formatting.include_basic_info", True):
                basic_info = MarkdownFormatter.format_basic_info(extract_result["metadata"])
            
            full_content = MarkdownFormatter.combine_content(
                basic_info=basic_info,
                text_content=extract_result["text"],
                tables=extract_result["tables"],
                table_format=self.config.get("formatting.table_format", "markdown")
            )
            
            with open(md_path, 'w', encoding='utf-8') as f:
                f.writelines(full_content)
            
            self.logger.info("  Done: " + md_path.name + " (Tables: " + str(len(extract_result["tables"])) + ")")
            self.stats["success"] += 1
            return True
            
        except Exception as e:
            self.logger.error("  Failed: " + pdf_name + " - " + str(e))
            self.stats["failed"] += 1
            return False
    
    def run(self):
        self.logger.info("="*60)
        self.logger.info("PDF to Markdown Workflow")
        self.logger.info("="*60)
        
        pdf_files = self.find_pdf_files()
        
        if not pdf_files:
            self.logger.warning("No PDF files found")
            return
        
        self.logger.info("Found " + str(len(pdf_files)) + " PDF files")
        
        for pdf_path in pdf_files:
            self.process_file(pdf_path)
        
        self._print_summary()
    
    def _print_summary(self):
        self.logger.info("\n" + "="*60)
        self.logger.info("Processing Summary")
        self.logger.info("="*60)
        self.logger.info("Total: " + str(self.stats["total"]))
        self.logger.info("Success: " + str(self.stats["success"]))
        self.logger.info("Failed: " + str(self.stats["failed"]))
        self.logger.info("Skipped: " + str(self.stats["skipped"]))
        self.logger.info("\nOutput directory: " + str(self.config.get("output.base_dir", "./output")))


def main():
    parser = argparse.ArgumentParser(description="PDF to Markdown converter")
    parser.add_argument("--config", "-c", default="config.yaml", help="Path to config file")
    parser.add_argument("--input", "-i", nargs="*", help="Input directories (overrides config)")
    parser.add_argument("--output", "-o", help="Output directory (overrides config)")
    parser.add_argument("--recursive", "-r", action="store_true", help="Recursively search subdirectories")
    parser.add_argument("--skip-existing", action="store_true", help="Skip existing files")
    parser.add_argument("--no-skip-existing", action="store_true", help="Don't skip existing files")
    
    args = parser.parse_args()
    
    config_manager = ConfigManager(args.config)
    
    if args.input:
        config_manager.config["input"]["directories"] = args.input
    
    if args.output:
        config_manager.config["output"]["base_dir"] = args.output
    
    if args.recursive:
        config_manager.config["input"]["recursive"] = True
    
    if args.skip_existing:
        config_manager.config["processing"]["skip_existing"] = True
    elif args.no_skip_existing:
        config_manager.config["processing"]["skip_existing"] = False
    
    processor = BatchProcessor(config_manager)
    processor.run()


if __name__ == "__main__":
    main()

