import os
import base64
import re
from pathlib import Path
import fitz  # PyMuPDF
from openai import OpenAI
import markdown

class GLMDocumentExtractor:
    def __init__(self):
        # Retrieve the Zhipu AI API Key
        self.api_key = os.environ.get("ZHIPU_API_KEY")
        self.model_name = "glm-4v-plus"  # Zhipu's flag-ship vision model
        self.base_url = "https://open.bigmodel.cn/api/paas/v4/"

    def extract(self, file_path: str | Path) -> dict:
        """
        Converts the document pages into images, sends them to Zhipu GLM-4V for visual OCR,
        and returns the formatted Markdown, HTML, and structured document dictionary.
        """
        if not self.api_key:
            raise ValueError(
                "ZHIPU_API_KEY environment variable is not configured. "
                "Please configure it to use the GLM-OCR engine."
            )

        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found at {file_path}")

        # Step 1: Render pages to images
        suffix = file_path.suffix.lower()
        images = []

        if suffix == ".pdf":
            # Convert PDF pages to PNG bytes using PyMuPDF
            doc = fitz.open(file_path)
            for page in doc:
                pix = page.get_pixmap(dpi=150)
                img_bytes = pix.tobytes("png")
                images.append(img_bytes)
        elif suffix in {".png", ".jpg", ".jpeg", ".tiff", ".tif"}:
            # Load image bytes directly
            with open(file_path, "rb") as f:
                images = [f.read()]
        else:
            raise ValueError(f"File format {suffix} not supported by GLM visual pipeline directly.")

        # Step 2: Query Zhipu GLM-4V for each page
        client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        markdown_pages = []

        for idx, img_bytes in enumerate(images):
            base64_img = base64.b64encode(img_bytes).decode("utf-8")
            
            prompt = (
                "Please perform high-fidelity visual OCR and layout structure extraction on this page. "
                "Convert all paragraphs, headings, bullet lists, and tables into clean Markdown format. "
                "Wrap all mathematical equations and formulas in LaTeX notation (use single $ for inline math, and double $$ for block math). "
                "Render tables cleanly using Markdown table format. "
                "Do NOT include any extra conversational text, introductions, or commentary. Only return the final markdown content of the page."
            )

            response = client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{base64_img}"
                                }
                            }
                        ]
                    }
                ],
                temperature=0.1
            )
            
            page_text = response.choices[0].message.content
            
            # Strip any markdown codeblock wrapping if returned by the LLM
            if page_text.startswith("```markdown"):
                page_text = page_text[11:]
            elif page_text.startswith("```"):
                page_text = page_text[3:]
            if page_text.endswith("```"):
                page_text = page_text[:-3]
                
            markdown_pages.append(page_text.strip())

        # Step 3: Format the outputs
        # Generate HTML from Markdown pages and join them with the page-break element
        html_pages = []
        for page_md in markdown_pages:
            html_content = markdown.markdown(page_md, extensions=['tables', 'fenced_code'])
            html_pages.append(html_content)

        full_html = '<div class="page-break"></div>'.join(html_pages)
        full_markdown = "\n\n---\n\n".join(markdown_pages)

        # Create a simplified structured document model
        document_dict = {
            "schema": "glm-vision-ocr-v1",
            "model_name": self.model_name,
            "total_pages": len(markdown_pages),
            "pages": [
                {
                    "page_no": i + 1,
                    "text_length": len(page_md),
                    "element_type": "text_block"
                }
                for i, page_md in enumerate(markdown_pages)
            ],
            "raw_pages": markdown_pages
        }

        return {
            "markdown": full_markdown,
            "html": full_html,
            "document": document_dict
        }
