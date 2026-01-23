from read import read
from pathlib import Path
import pyautogui
import time


def main() -> None:
    # Build an absolute path to avoid Windows backslash escape issues
    image_path = Path(__file__).resolve().parent / "screenshots" / "image.png"
    text = read(image_path)
    print(text)
    pyautogui.write(text, interval=0.05)
    


if __name__ == "__main__":
    main()
