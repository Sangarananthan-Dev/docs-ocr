import os
# Disable Hugging Face symlinks on Windows to avoid privilege issues
os.environ["HF_HUB_DISABLE_SYMLINKS"] = "1"

import json
from pathlib import Path
from docling.document_converter import DocumentConverter

class TrustDocumentExtractor:
    def __init__(self):
        # Initialize the Docling document converter
        self.converter = DocumentConverter()

    def extract(self, pdf_path: str | Path) -> dict:
        """
        Runs Docling conversion on the PDF and returns the raw extracted Markdown and HTML.
        """
        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"File not found at {pdf_path}")

        # Run Docling conversion
        result = self.converter.convert(pdf_path)
        doc = result.document

        # Export to Markdown and HTML formats
        markdown_output = doc.export_to_markdown()
        html_output = doc.export_to_html()

        return {
            "markdown": markdown_output,
            "html": html_output
        }

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python extractor.py <pdf_path>")
        sys.exit(1)
        
    extractor = TrustDocumentExtractor()
    results = extractor.extract(sys.argv[1])
    print(json.dumps(results, indent=2))
