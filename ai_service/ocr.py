import easyocr
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

reader = easyocr.Reader(['en'], gpu=False)


def extract_text(image_path):
    results = reader.readtext(image_path)
    text = " ".join([res[1] for res in results])
    return text
