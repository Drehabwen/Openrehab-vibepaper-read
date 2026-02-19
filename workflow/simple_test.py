
import pdfplumber
from pathlib import Path


def simple_convert():
    base_dir = Path(__file__).parent.parent
    zongshu_dir = base_dir / "综述类"
    output_dir = base_dir / "workflow" / "output" / "综述类"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    pdf_files = list(zongshu_dir.glob("*.pdf"))[:1]
    
    for pdf_path in pdf_files:
        print("Processing:", pdf_path.name)
        
        md_path = output_dir / (pdf_path.stem + ".md")
        
        text_content = []
        
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    text_content.append(text)
        
        full_content = []
        full_content.append("# Paper Content\n")
        full_content.append("\n---\n")
        full_content.append("## Basic Info\n")
        full_content.append("\n")
        full_content.append("- Source: " + pdf_path.name + "\n")
        full_content.append("- Pages: " + str(len(pdf.pages)) + "\n")
        full_content.append("\n---\n")
        full_content.append("## Main Text\n")
        full_content.append("\n\n".join(text_content))
        
        with open(md_path, 'w', encoding='utf-8') as f:
            f.writelines(full_content)
        
        print("Completed:", md_path.name)


if __name__ == "__main__":
    simple_convert()

