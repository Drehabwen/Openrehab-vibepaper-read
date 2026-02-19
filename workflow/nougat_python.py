
import os
from pathlib import Path

os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"

import torch
from nougat import NougatModel
from nougat.utils.dataset import LazyDataset
from nougat.utils.checkpoint import get_checkpoint
from nougat.postprocessing import markdown_compatible
from PIL import Image
import pypdfium2 as pdfium

pdf_path = Path(r"d:\TEST\汇报\艾灸干预运动疲劳\实验类\艾灸大鼠实验 研究生The Regulatory Effect and Mechanism of Moxibustion at Shenque (CV 8) on Spleen Immunity in Rats with Long-Term Exercise-Induced Fatigue.pdf")
output_dir = Path(r"d:\TEST\汇报\艾灸干预运动疲劳\workflow\nougat_output")
output_dir.mkdir(exist_ok=True)

print("Loading Nougat model...")
checkpoint = get_checkpoint()
model = NougatModel.from_pretrained(checkpoint)
model = model.to(torch.device("cuda" if torch.cuda.is_available() else "cpu"))
model.eval()

print(f"Processing PDF: {pdf_path}")
pages = []
pdf = pdfium.PdfDocument(pdf_path)
for page in pdf:
    bitmap = page.render(
        scale=2,
        rotation=0,
    )
    pil_image = Image.fromarray(bitmap.to_numpy())
    pages.append(pil_image)

print(f"Extracted {len(pages)} pages")

dataset = LazyDataset(pages, model.encoder.prepare_input)
predictions = [""] * len(dataset)

for idx in range(len(dataset)):
    try:
        image, _ = dataset[idx]
        image = image.unsqueeze(0).to(model.device)
        with torch.no_grad():
            outputs = model.inference(image, early_stopping=True)
        predictions[idx] = markdown_compatible(outputs["predictions"][0])
        print(f"Processed page {idx + 1}/{len(dataset)}")
    except Exception as e:
        print(f"Error processing page {idx + 1}: {e}")
        predictions[idx] = ""

full_text = "\n\n".join(predictions)
output_file = output_dir / (pdf_path.stem + ".md")
with open(output_file, "w", encoding="utf-8") as f:
    f.write(full_text)

print(f"\nSaved to: {output_file}")

