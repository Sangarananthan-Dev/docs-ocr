import os
# Disable Hugging Face symlinks on Windows to avoid privilege issues
os.environ["HF_HUB_DISABLE_SYMLINKS"] = "1"

import json
from pathlib import Path
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, TableFormerMode

class TrustDocumentExtractor:
    def __init__(self):
        # Configure pipeline options for maximum extraction capabilities (tables, formulas, OCR)
        pipeline_options = PdfPipelineOptions(
            do_table_structure=True,
            do_ocr=True,
            do_formula_enrichment=True
        )
        pipeline_options.table_structure_options.mode = TableFormerMode.ACCURATE

        # Initialize Docling with custom format options for PDFs
        self.converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
            }
        )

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

        # Export to Markdown, HTML, and native Dict formats
        markdown_output = doc.export_to_markdown()
        html_output = doc.export_to_html()
        document_dict = doc.export_to_dict()

        # Extract only the content inside <body>...</body> to allow frontend pagination
        import re
        body_match = re.search(r"<body[^>]*>(.*?)<\/body>", html_output, re.DOTALL | re.IGNORECASE)
        clean_html = body_match.group(1) if body_match else html_output

        return {
            "markdown": markdown_output,
            "html": clean_html,
            "document": document_dict
        }

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python extractor.py <pdf_path>")
        sys.exit(1)
        
    extractor = TrustDocumentExtractor()
    results = extractor.extract(sys.argv[1])
    print(json.dumps(results, indent=2))
