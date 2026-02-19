
from pathlib import Path
import logging
from datetime import datetime

from .config import Config
from .pdf_extractor import PDFExtractor
from .image_extractor import ImageExtractor
from .formatter import MarkdownFormatter


class BatchProcessor:
    def __init__(self):
        Config.init_dirs()
        self._setup_logging()
        self.results = {
            "success": [],
            "failed": [],
            "skipped": []
        }
    
    def _setup_logging(self):
        log_file = Config.LOGS_DIR / ("conversion_" + datetime.now().strftime('%Y%m%d_%H%M%S') + ".log")
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info("Log file: " + str(log_file))
    
    def process_single_pdf(self, pdf_path, output_dir):
        pdf_name = pdf_path.name
        
        try:
            self.logger.info("Processing: " + pdf_name)
            
            md_path = output_dir / (pdf_path.stem + ".md")
            
            if md_path.exists():
                self.logger.info("  Skipped: File exists " + md_path.name)
                self.results["skipped"].append(pdf_name)
                return True, "File exists"
            
            extractor = PDFExtractor(pdf_path)
            text_content, page_count = extractor.extract_text()
            tables = extractor.extract_tables()
            metadata = extractor.get_metadata()
            
            img_extractor = ImageExtractor(pdf_path, Config.IMAGES_DIR)
            images = img_extractor.extract_images()
            
            basic_info = MarkdownFormatter.format_basic_info(metadata)
            
            full_content = MarkdownFormatter.combine_content(
                basic_info=basic_info,
                text_content=text_content,
                tables=tables,
                images=images,
                images_dir=Config.IMAGES_DIR
            )
            
            with open(md_path, 'w', encoding='utf-8') as f:
                f.writelines(full_content)
            
            self.logger.info("  Done: " + md_path.name + " (Pages: " + str(page_count) + ", Tables: " + str(len(tables)) + ", Images: " + str(len(images)) + ")")
            self.results["success"].append({
                "file": pdf_name,
                "pages": page_count,
                "tables": len(tables),
                "images": len(images)
            })
            
            return True, "Success"
            
        except Exception as e:
            self.logger.error("  Failed: " + pdf_name + " - " + str(e))
            self.results["failed"].append({
                "file": pdf_name,
                "error": str(e)
            })
            return False, str(e)
    
    def process_directory(self, source_dir, output_dir, category):
        self.logger.info("\n" + "="*60)
        self.logger.info("Processing " + category)
        self.logger.info("="*60)
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        pdf_files = list(source_dir.glob("*.pdf"))
        
        if not pdf_files:
            self.logger.warning("  No PDF files found: " + str(source_dir))
            return
        
        self.logger.info("  Found " + str(len(pdf_files)) + " PDF files")
        
        for pdf_file in pdf_files:
            self.process_single_pdf(pdf_file, output_dir)
    
    def run(self):
        self.logger.info("\n" + "="*60)
        self.logger.info("PDF to Markdown Workflow Started")
        self.logger.info("="*60)
        
        self.process_directory(Config.ZONGSHU_DIR, Config.OUTPUT_ZONGSHU, "Zongshu")
        self.process_directory(Config.SHIYAN_DIR, Config.OUTPUT_SHIYAN, "Shiyan")
        
        self._print_summary()
    
    def _print_summary(self):
        self.logger.info("\n" + "="*60)
        self.logger.info("Processing Summary")
        self.logger.info("="*60)
        
        success_count = len(self.results["success"])
        failed_count = len(self.results["failed"])
        skipped_count = len(self.results["skipped"])
        
        self.logger.info("Success: " + str(success_count))
        self.logger.info("Failed: " + str(failed_count))
        self.logger.info("Skipped: " + str(skipped_count))
        
        if self.results["failed"]:
            self.logger.warning("\nFailed files:")
            for item in self.results["failed"]:
                self.logger.warning("  - " + item["file"] + ": " + item["error"])
        
        self.logger.info("\nOutput directory: " + str(Config.OUTPUT_DIR))

