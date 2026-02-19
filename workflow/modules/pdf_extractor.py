
import pdfplumber
from pathlib import Path


class PDFExtractor:
    def __init__(self, pdf_path):
        self.pdf_path = Path(pdf_path)
        self.pages_data = []
        
    def extract_text(self):
        full_text = []
        page_count = 0
        
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                page_count = len(pdf.pages)
                
                for i, page in enumerate(pdf.pages):
                    text = page.extract_text()
                    if text:
                        full_text.append(text)
                    
                    self.pages_data.append({
                        "page_num": i + 1,
                        "text": text,
                        "has_text": bool(text)
                    })
            
            return "\n\n".join(full_text), page_count
            
        except Exception as e:
            raise Exception("PDF提取失败: " + str(e))
    
    def extract_tables(self):
        tables = []
        
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    page_tables = page.extract_tables()
                    if page_tables:
                        for table_idx, table in enumerate(page_tables):
                            tables.append({
                                "page_num": i + 1,
                                "table_idx": table_idx,
                                "data": table
                            })
            
            return tables
            
        except Exception as e:
            raise Exception("表格提取失败: " + str(e))
    
    def get_metadata(self):
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                return {
                    "filename": self.pdf_path.name,
                    "stem": self.pdf_path.stem,
                    "total_pages": len(pdf.pages),
                    "metadata": pdf.metadata
                }
        except Exception as e:
            raise Exception("元数据获取失败: " + str(e))

