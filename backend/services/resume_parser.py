import io
import hashlib

import fitz  # PyMuPDF
from docx import Document as DocxDocument


class ResumeParser:
    """Extracts text content from PDF and DOCX resume files."""

    SUPPORTED_EXTENSIONS = (".pdf", ".docx")

    @staticmethod
    def parse(file_bytes: bytes, filename: str) -> str:
        """Parse resume file and return extracted text."""
        lower = filename.lower()
        if lower.endswith(".pdf"):
            return ResumeParser._parse_pdf(file_bytes)
        elif lower.endswith(".docx"):
            return ResumeParser._parse_docx(file_bytes)
        else:
            raise ValueError(
                f"Unsupported file format. Please upload a PDF or DOCX file."
            )

    @staticmethod
    def _parse_pdf(file_bytes: bytes) -> str:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        pages = []
        for page in doc:
            text = page.get_text()
            if text.strip():
                pages.append(text)
        doc.close()
        if not pages:
            raise ValueError("Could not extract text from PDF. The file may be image-based.")
        return "\n".join(pages)

    @staticmethod
    def _parse_docx(file_bytes: bytes) -> str:
        doc = DocxDocument(io.BytesIO(file_bytes))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        if not paragraphs:
            raise ValueError("Could not extract text from DOCX. The file appears to be empty.")
        return "\n".join(paragraphs)

    @staticmethod
    def compute_hash(file_bytes: bytes) -> str:
        return hashlib.sha256(file_bytes).hexdigest()
