
import os
from pathlib import Path

os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
os.environ["IN_STREAMLIT"] = "true"

from marker.convert import convert_single_pdf
from marker.models import load_all_models

pdf_path = r"d:\TEST\汇报\艾灸干预运动疲劳\实验类\艾灸大鼠实验 研究生The Regulatory Effect and Mechanism of Moxibustion at Shenque (CV 8) on Spleen Immunity in Rats with Long-Term Exercise-Induced Fatigue.pdf"
output_dir = Path(r"d:\TEST\汇报\艾灸干预运动疲劳\workflow\marker_output")
output_dir.mkdir(exist_ok=True)

print("Loading models (this will download them if not present)...")
model_lst = load_all_models()

print(f"Converting: {pdf_path}")
full_text, images, out_meta = convert_single_pdf(pdf_path, model_lst)

output_file = output_dir / (Path(pdf_path).stem + ".md")
with open(output_file, "w", encoding="utf-8") as f:
    f.write(full_text)

print(f"Saved to: {output_file}")
print(f"\nMetadata: {out_meta}")
print(f"\nNumber of images: {len(images)}")

