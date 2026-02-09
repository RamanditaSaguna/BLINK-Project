import os
from mistralai import Mistral
from pathlib import Path
from src.core.config import settings
import logging

logger = logging.getLogger(__name__)

class MistralOCRClient:
    def __init__(self):
        self.api_key = settings.MISTRAL_API_KEY
        if not self.api_key:
            raise ValueError("MISTRAL_API_KEY is not set in environment variables.")
        self.client = Mistral(api_key=self.api_key)

    async def ocr_pdf(self, file_path: str) -> str:
        """
        Uploads a PDF to Mistral OCR and returns the markdown string.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        filename = path.name
        try:
            # 1. Upload file
            logger.info(f"Uploading {filename} to Mistral...")
            with open(file_path, "rb") as f:
                uploaded_file = self.client.files.upload(
                    file={
                        "file_name": filename,
                        "content": f,
                    },
                    purpose="ocr"
                )
            
            # 2. Process with OCR
            logger.info(f"Processing OCR for {filename}...")
            signed_url = self.client.files.get_signed_url(file_id=uploaded_file.id)
            ocr_response = self.client.ocr.process(
                document={
                    "type": "document_url",
                    "document_url": signed_url.url,
                },
                model="mistral-ocr-latest",
                include_image_base64=False 
            )
            
            # 3. Combine pages into single markdown
            full_markdown = ""
            for page in ocr_response.pages:
                full_markdown += page.markdown + "\n\n"
            
            logger.info(f"OCR completed for {filename}")
            return full_markdown

        except Exception as e:
            logger.error(f"Mistral OCR failed: {e}")
            raise e

mistral_client = MistralOCRClient()
