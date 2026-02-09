import re
import logging

logger = logging.getLogger(__name__)

class ContentCleaner:
    def __init__(self):
        # Regex to capture the header block often found in SOPs
        # Adjust patterns based on "13.1.14 Manajemen Email.pdf" structure
        self.metadata_pattern = {
            "title": r"JUDUL\s*:\s*(.+)",
            "doc_no": r"NO\. DOKUMEN\s*:\s*(.+)",
            "revision": r"REVISI\s*:\s*(.+)",
            "date": r"TGL\. BERLAKU\s*:\s*(.+)"
        }
        
    def extract_metadata(self, markdown_text: str) -> dict:
        """
        Extracts metadata from the first page/header of the document.
        """
        metadata = {}
        # Limit search to first 2000 characters to save time
        header_section = markdown_text[:2000]
        
        for key, pattern in self.metadata_pattern.items():
            match = re.search(pattern, header_section, re.IGNORECASE)
            if match:
                metadata[key] = match.group(1).strip()
            else:
                metadata[key] = "Unknown"
        
        return metadata

    def remove_noise(self, markdown_text: str) -> str:
        """
        Removes recurring header noise from BGR SOP documents.
        """
        # 1. Remove "Halaman X dari Y" markers
        cleaned = re.sub(r"Halaman\s*:\s*\d+\s*dari\s*\d+", "", markdown_text, flags=re.IGNORECASE)
        
        # 2. BGR specific Header Table Removal
        # The header is typically a markdown table starting with "BGR" and containing document info.
        # We'll use a regex that matches the start of the table block up to the revision line.
        # Pattern matches:
        # | BGR ... (multiple lines) ... | ... Halaman ... |
        
        # This regex looks for the block starting with | BGR and ending with the line containing "Halaman :" 
        # (which we partially cleaned above, but the structure remains) or just the table structure.
        
        # Heuristic: Remove top-level table blocks that contain "SISTEM OPERASIONAL PROSEDUR"
        # We split by double newlines to isolate blocks
        blocks = markdown_text.split('\n\n')
        filtered_blocks = []
        
        first_header_kept = False
        
        for block in blocks:
            # Check if this block looks like the BGR header
            if "| BGR" in block and "SISTEM OPERASIONAL PROSEDUR" in block:
                if not first_header_kept:
                    # Keep the metadata from the very first page
                    filtered_blocks.append(block)
                    first_header_kept = True
                else:
                    # Skip subsequent headers
                    continue
            else:
                filtered_blocks.append(block)
                
        return "\n\n".join(filtered_blocks)

cleaner = ContentCleaner()
