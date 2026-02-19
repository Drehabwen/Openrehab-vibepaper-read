
from pathlib import Path


class ImageExtractor:
    def __init__(self, pdf_path, output_dir):
        self.pdf_path = Path(pdf_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def extract_images(self):
        extracted_images = []
        
        try:
            try:
                import fitz
                doc = fitz.open(self.pdf_path)
                
                for page_num in range(len(doc)):
                    page = doc[page_num]
                    image_list = page.get_images(full=True)
                    
                    for img_idx, img in enumerate(image_list):
                        xref = img[0]
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        image_ext = base_image["ext"]
                        
                        image_filename = self.pdf_path.stem + "_page" + str(page_num + 1) + "_img" + str(img_idx + 1) + "." + image_ext
                        image_path = self.output_dir / image_filename
                        
                        with open(image_path, "wb") as f:
                            f.write(image_bytes)
                        
                        extracted_images.append({
                            "page_num": page_num + 1,
                            "img_idx": img_idx + 1,
                            "filename": image_filename,
                            "path": str(image_path),
                            "extension": image_ext
                        })
                
                doc.close()
                
            except ImportError:
                print("  提示: 未安装 PyMuPDF，跳过图片提取")
                
            return extracted_images
            
        except Exception as e:
            print("  图片提取跳过: " + str(e))
            return []

