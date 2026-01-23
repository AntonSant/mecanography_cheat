from read import read
from pathlib import Path
import pyautogui
import os


def main() -> None:
    # Build an absolute path to avoid Windows backslash escape issues
    image_path = Path(__file__).resolve().parent / "screenshots" / "image.png"
    text = read(image_path)
    pyautogui.write(text, interval=0.01)
    print(text)
    # Remove the screenshot after processing to avoid reuse
    try:
        if image_path.exists():
            image_path.unlink()
    except OSError as exc:
        print(f"Warning: could not delete screenshot {image_path}: {exc}")


if __name__ == "__main__":
    main()
