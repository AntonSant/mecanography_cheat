import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance
import easyocr
import torch
import cv2

# Decide GPU usage based on CUDA availability (NVIDIA only)
use_gpu = torch.cuda.is_available()
print(f"CUDA available: {use_gpu}")

reader = easyocr.Reader(['en'], gpu=use_gpu)

# Build an absolute path to avoid Windows backslash escape issues
image_path = Path(__file__).resolve().parent / "screenshots" / "1.png"

if not image_path.exists():
    print(f"Image not found at: {image_path}")
    sys.exit(1)

# Load and preprocess image
image = Image.open(image_path)

# Optional: Enhance contrast
enhancer = ImageEnhance.Contrast(image)
image = enhancer.enhance(10.0)  # Adjust factor as needed

# Convert to numpy array
image_np = np.array(image)

# Convert to grayscale
gray = cv2.cvtColor(image_np, cv2.COLOR_BGR2GRAY)

# Apply thresholding
_, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

# Optional: Denoise
denoised = cv2.fastNlMeansDenoising(thresh, h=20)

# Resize image to improve OCR accuracy (larger text is easier to recognize)
scale_factor = 2
height, width = denoised.shape
resized = cv2.resize(denoised, (width * scale_factor, height * scale_factor), interpolation=cv2.INTER_CUBIC)

# Run OCR with enhanced parameters
result = reader.readtext(
    resized, 
    detail=1, 
    paragraph=False,
    width_ths=0.5,   # Lower threshold for word grouping (helps avoid unwanted spaces)
    text_threshold=0.7,  # Higher threshold for character detection
    low_text=0.4
)

for bbox, text, confidence in result:
    # Clean up extra spaces
    text_cleaned = ' '.join(text.split())
    print(f"text: {text_cleaned}/ confidence: {confidence:.3f}")
