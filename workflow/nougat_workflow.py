
import os
import sys
import subprocess
from pathlib import Path

def main():
    base_dir = Path(r"d:\TEST\汇报\艾灸干预运动疲劳")
    input_dirs = {
        "实验类": base_dir / "实验类",
        "综述类": base_dir / "综述类"
    }
    output_base = base_dir / "workflow" / "output_nougat"
    
    for category, input_dir in input_dirs.items():
        output_dir = output_base / category
        output_dir.mkdir(parents=True, exist_ok=True)
        
        pdf_files = list(input_dir.glob("*.pdf"))
        print(f"Processing {len(pdf_files)} files in {category}...")
        
        for pdf_path in pdf_files:
            print(f"  Converting: {pdf_path.name}")
            
            cmd = [
                str(Path(sys.executable).parent / "nougat.exe"),
                str(pdf_path),
                "-o", str(output_dir),
                "--no-skipping"
            ]
            
            try:
                subprocess.run(cmd, check=True, shell=True)
                print(f"  ✓ Successfully converted: {pdf_path.name}")
            except subprocess.CalledProcessError as e:
                print(f"  ✗ Failed to convert {pdf_path.name}: {e}")
    
    print("\nAll done!")

if __name__ == "__main__":
    main()

