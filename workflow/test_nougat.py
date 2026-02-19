
import os
import sys

pdf_path = r"d:\TEST\汇报\艾灸干预运动疲劳\实验类\艾灸大鼠实验 研究生The Regulatory Effect and Mechanism of Moxibustion at Shenque (CV 8) on Spleen Immunity in Rats with Long-Term Exercise-Induced Fatigue.pdf"
output_dir = r"d:\TEST\汇报\艾灸干预运动疲劳\workflow\test_output"

os.makedirs(output_dir, exist_ok=True)

cmd = [
    sys.executable.replace("python.exe", "nougat.exe"),
    pdf_path,
    "-o", output_dir,
    "--no-skipping"
]

print(f"Running: {' '.join(cmd)}")
import subprocess
subprocess.run(cmd, shell=True)

