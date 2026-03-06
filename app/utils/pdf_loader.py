from pypdf import PdfReader
from pypdf.errors import PdfReadError

def extract_text_from_pdf(pdf_path: str) -> str:
    try:
        reader = PdfReader(pdf_path)
        full_text = ""

        for page in reader.pages:
            try:
                text = page.extract_text()
                if text:
                    full_text += text + "\n"
            except Exception:
                continue  # skip problematic page

        return full_text

    except Exception as e:
        print(f"Failed to read {pdf_path}: {e}")
        return ""