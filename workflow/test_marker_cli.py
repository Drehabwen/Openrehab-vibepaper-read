
import os
import sys
import subprocess
from pathlib import Path

pdf_path = r"d:\TEST\汇报\艾灸干预运动疲劳\实验类\艾灸大鼠实验 研究生The Regulatory Effect and Mechanism of Moxibustion at Shenque (CV 8) on Spleen Immunity in Rats with Long-Term Exercise-Induced Fatigue.pdf"
output_dir = Path(r"d:\TEST\汇报\艾灸干预运动疲劳\workflow\marker_output")
output_dir.mkdir(exist_ok=True)

cmd = [
    sys.executable,
    "-m", "marker",
    pdf_path,
    str(output_dir),
    "--output_dir", str(output_dir),
    "--max_pages", "10"
]

print(f"Running: {' '.join(cmd)}")
try:
    subprocess.run(cmd, check=True, shell=True)
    print("Success!")
except subprocess.CalledProcessError as e:
    print(f"Error: {e}")

