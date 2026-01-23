import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance
import easyocr
import cv2
import warnings
import os


def read(image_path: Path) -> str:
    # Suppress warnings
    warnings.filterwarnings("ignore")
    os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"  # Suppress TensorFlow warnings

    reader = easyocr.Reader(["en"], verbose=False, gpu=False)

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
    resized = cv2.resize(
        denoised,
        (width * scale_factor, height * scale_factor),
        interpolation=cv2.INTER_CUBIC,
    )

    # Run OCR with enhanced parameters
    result = reader.readtext(
        resized,
        detail=1,
        paragraph=False,
        width_ths=0.5,  # Lower threshold for word grouping (helps avoid unwanted spaces)
        text_threshold=0.7,  # Higher threshold for character detection
        low_text=0.4,
    )
    final_paragraph = list[str]()
    primer = True
    for bbox, text, confidence in result:
        # Clean up extra spaces
        text_cleaned = (
            text.replace(" ", "")
            .replace("0", "o")
            .replace("8", "s")
            .replace("5", "s")
            .replace("1", "l")
            .replace("$", "s")
            .replace("9", "g")
        )
        if not primer and final_paragraph[-1][-1] != ".":
            text_cleaned = text_cleaned.lower()
        final_paragraph.append(text_cleaned)
        primer = False

    final_paragraph[0] = final_paragraph[0][0].upper() + final_paragraph[0][1:]

    return " ".join(final_paragraph)
