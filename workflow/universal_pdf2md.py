
import pdfplumber
from pathlib import Path
import logging
from datetime import datetime
import argparse
import json


class UniversalPDF2MD:
    def __init__(self, config=None):
        self.config = self._get_default_config()
        if config:
            self._merge_config(self.config, config)
        self.logger = self._setup_logger()
        self.stats = {
            "total": 0,
            "success": 0,
            "failed": 0,
            "skipped": 0
        }
        self._init_dirs()
    
    def _get_default_config(self):
        return {
            "input": {
                "directories": [],
                "recursive": False,
                "file_pattern": "*.pdf"
            },
            "output": {
                "base_dir": "./output",
                "preserve_structure": True
            },
            "processing": {
                "extract_text": True,
                "extract_tables": True,
                "skip_existing": True
            },
            "formatting": {
                "include_basic_info": True
            }
        }
    
    def _merge_config(self, base, update):
        for k, v in update.items():
            if isinstance(v, dict) and k in base and isinstance(base[k], dict):
                self._merge_config(base[k], v)
            else:
                base[k] = v
    
    def _setup_logger(self):
        logger = logging.getLogger("pdf2md")
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        return logger
    
    def _init_dirs(self):
        output_dir = Path(self.config["output"]["base_dir"])
        output_dir.mkdir(parents=True, exist_ok=True)
    
    def _format_table(self, table_data):
        if not table_data or len(table_data) == 0:
            return ""
        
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
                    cleaned_row.append("")
            while len(cleaned_row) < max_cols:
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
    
    def _extract_pdf(self, pdf_path):
        result = {
            "text": "",
            "tables": [],
            "metadata": {}
        }
        
        with pdfplumber.open(pdf_path) as pdf:
            result["metadata"] = {
                "filename": pdf_path.name,
                "total_pages": len(pdf.pages)
            }
            
            text_parts = []
            for i, page in enumerate(pdf.pages):
                if self.config["processing"]["extract_text"]:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
                
                if self.config["processing"]["extract_tables"]:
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
    
    def _get_output_path(self, pdf_path):
        output_dir = Path(self.config["output"]["base_dir"])
        
        if self.config["output"]["preserve_structure"]:
            input_dirs = [Path(d) for d in self.config["input"]["directories"]]
            rel_path = None
            
            for base_dir in input_dirs:
                try:
                    parent_dir = base_dir.parent
                    rel_path = pdf_path.relative_to(parent_dir)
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
        return output_path / (pdf_path.stem + ".md")
    
    def process_file(self, pdf_path):
        pdf_name = pdf_path.name
        self.stats["total"] += 1
        
        try:
            self.logger.info("Processing: %s", pdf_name)
            
            md_path = self._get_output_path(pdf_path)
            
            if self.config["processing"]["skip_existing"] and md_path.exists():
                self.logger.info("  Skipped: File exists")
                self.stats["skipped"] += 1
                return True
            
            extract_result = self._extract_pdf(pdf_path)
            
            content_parts = []
            content_parts.append("# Paper Content\n")
            content_parts.append("\n---\n")
            
            if self.config["formatting"]["include_basic_info"]:
                content_parts.append("## Basic Info\n\n")
                content_parts.append("| Item | Content |\n")
                content_parts.append("|------|---------|\n")
                content_parts.append("| **Source** | " + extract_result["metadata"]["filename"] + " |\n")
                content_parts.append("| **Pages** | " + str(extract_result["metadata"]["total_pages"]) + " |\n")
                content_parts.append("\n---\n")
            
            if extract_result["text"]:
                content_parts.append("## Main Text\n")
                content_parts.append(extract_result["text"])
            
            if extract_result["tables"]:
                content_parts.append("\n---\n")
                content_parts.append("## Tables\n")
                
                for table in extract_result["tables"]:
                    content_parts.append("\n### Page " + str(table["page_num"]) + " - Table " + str(table["table_idx"] + 1) + "\n")
                    formatted_table = self._format_table(table["data"])
                    content_parts.append(formatted_table)
            
            with open(md_path, 'w', encoding='utf-8') as f:
                f.writelines(content_parts)
            
            self.logger.info("  Done: %s (Tables: %d)", md_path.name, len(extract_result["tables"]))
            self.stats["success"] += 1
            return True
            
        except Exception as e:
            self.logger.error("  Failed: %s - %s", pdf_name, str(e))
            self.stats["failed"] += 1
            return False
    
    def find_pdf_files(self):
        pdf_files = []
        directories = self.config["input"]["directories"]
        recursive = self.config["input"]["recursive"]
        file_pattern = self.config["input"]["file_pattern"]
        
        for dir_path in directories:
            dir_path = Path(dir_path)
            if not dir_path.exists():
                self.logger.warning("Directory not found: %s", str(dir_path))
                continue
            
            if recursive:
                files = dir_path.rglob(file_pattern)
            else:
                files = dir_path.glob(file_pattern)
            
            pdf_files.extend(files)
        
        return pdf_files
    
    def run(self):
        self.logger.info("=" * 60)
        self.logger.info("Universal PDF to Markdown")
        self.logger.info("=" * 60)
        
        pdf_files = self.find_pdf_files()
        
        if not pdf_files:
            self.logger.warning("No PDF files found")
            return
        
        self.logger.info("Found %d PDF files", len(pdf_files))
        
        for pdf_path in pdf_files:
            self.process_file(pdf_path)
        
        self._print_summary()
    
    def _print_summary(self):
        self.logger.info("\n" + "=" * 60)
        self.logger.info("Processing Summary")
        self.logger.info("=" * 60)
        self.logger.info("Total: %d", self.stats["total"])
        self.logger.info("Success: %d", self.stats["success"])
        self.logger.info("Failed: %d", self.stats["failed"])
        self.logger.info("Skipped: %d", self.stats["skipped"])
        self.logger.info("\nOutput directory: %s", str(self.config["output"]["base_dir"]))


def main():
    parser = argparse.ArgumentParser(description="Universal PDF to Markdown converter")
    parser.add_argument("--input", "-i", nargs="*", default=["../综述类", "../实验类"], help="Input directories")
    parser.add_argument("--output", "-o", default="./output", help="Output directory")
    parser.add_argument("--recursive", "-r", action="store_true", help="Recursively search subdirectories")
    parser.add_argument("--skip-existing", action="store_true", help="Skip existing files")
    parser.add_argument("--no-skip-existing", action="store_true", help="Don't skip existing files")
    parser.add_argument("--config", help="Path to JSON config file")
    
    args = parser.parse_args()
    
    config = {}
    
    if args.config:
        try:
            with open(args.config, 'r', encoding='utf-8') as f:
                config = json.load(f)
        except Exception as e:
            print(f"Warning: Failed to load config file: {e}")
    
    if "input" not in config:
        config["input"] = {}
    
    if args.input:
        config["input"]["directories"] = args.input
    
    if args.output:
        if "output" not in config:
            config["output"] = {}
        config["output"]["base_dir"] = args.output
    
    if args.recursive:
        config["input"]["recursive"] = True
    
    if "processing" not in config:
        config["processing"] = {}
    
    if args.skip_existing:
        config["processing"]["skip_existing"] = True
    elif args.no_skip_existing:
        config["processing"]["skip_existing"] = False
    
    converter = UniversalPDF2MD(config)
    converter.run()


if __name__ == "__main__":
    main()

