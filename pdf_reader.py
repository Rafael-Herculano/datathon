import pdfplumber
import io


def extract_text_from_pdf(file) -> str:
    """
    Extrai texto de um arquivo PDF.
    Aceita tanto um path (str) quanto um objeto de arquivo (bytes/BytesIO).
    """
    text_parts = []

    if isinstance(file, (str, bytes)):
        if isinstance(file, bytes):
            file = io.BytesIO(file)
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
    else:
        # Streamlit UploadedFile ou similar
        bytes_data = file.read()
        with pdfplumber.open(io.BytesIO(bytes_data)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)

    return "\n\n".join(text_parts)
