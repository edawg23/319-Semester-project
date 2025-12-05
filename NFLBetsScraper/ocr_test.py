from PIL import Image
import pytesseract

# Path to Tesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Load test image
img = Image.open("sample_bet.png")

# Run OCR
text = pytesseract.image_to_string(img)

print("OCR Output:")
print(text)
