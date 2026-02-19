import pdfplumber
import os
from pathlib import Path

def convert_pdf_to_md(pdf_path, output_dir):
    """将PDF转换为Markdown格式"""
    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)
    
    # 创建输出目录
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 输出文件路径
    md_path = output_dir / f"{pdf_path.stem}.md"
    
    print(f"正在处理: {pdf_path.name}")
    
    # 提取文本
    text_content = []
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            # 添加标题
            text_content.append(f"# {pdf_path.stem}\n\n")
            text_content.append(f"**来源**: {pdf_path.name}\n\n")
            text_content.append(f"**总页数**: {len(pdf.pages)}\n\n")
            text_content.append("---\n\n")
            
            # 提取每一页
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                text_content.append(f"## 第 {i+1} 页\n\n")
                if text:
                    text_content.append(text)
                else:
                    text_content.append("[本页无文字内容]\n")
                text_content.append("\n\n---\n\n")
        
        # 写入文件
        with open(md_path, 'w', encoding='utf-8') as f:
            f.writelines(text_content)
        
        print(f"  ✓ 已保存: {md_path.name}")
        return True
        
    except Exception as e:
        print(f"  ✗ 处理失败: {str(e)}")
        return False

def main():
    # PDF文件夹
    base_dir = Path(r"d:\TEST\汇报\艾灸干预运动疲劳")
    
    # 转换综述类
    zongshu_dir = base_dir / "综述类"
    output_zongshu = base_dir / "转换结果" / "综述类"
    
    # 转换实验类
    shiyan_dir = base_dir / "实验类"
    output_shiyan = base_dir / "转换结果" / "实验类"
    
    success_count = 0
    fail_count = 0
    
    # 处理综述类
    print("\n=== 转换综述类论文 ===")
    for pdf_file in zongshu_dir.glob("*.pdf"):
        if convert_pdf_to_md(pdf_file, output_zongshu):
            success_count += 1
        else:
            fail_count += 1
    
    # 处理实验类
    print("\n=== 转换实验类论文 ===")
    for pdf_file in shiyan_dir.glob("*.pdf"):
        if convert_pdf_to_md(pdf_file, output_shiyan):
            success_count += 1
        else:
            fail_count += 1
    
    print(f"\n=== 转换完成 ===")
    print(f"成功: {success_count} 篇")
    print(f"失败: {fail_count} 篇")
    print(f"\n输出目录: {base_dir / '转换结果'}")

if __name__ == "__main__":
    main()
