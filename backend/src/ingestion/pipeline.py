from src.ingestion.mistral import mistral_client
from src.ingestion.cleaner import cleaner
from src.ingestion.splitter import splitter
from src.rag_engine.vector_db import vector_db
import logging
import os

logger = logging.getLogger(__name__)

async def run_ingestion_pipeline(file_path: str):
    """
    Orchestrates the full ingestion process: PDF -> OCR -> Clean -> Split -> Vector DB.
    Returns the final chunks ready for embedding.
    """
    logger.info(f"Starting ingestion pipeline for {file_path}")
    
    base_name = os.path.basename(file_path)

    # 0. Clean old vectors (Prevent Duplication on Re-upload)
    logger.info(f"Ensuring clean slate for {base_name}...")
    try:
        vector_db.delete_document(base_name)
    except Exception as e:
        logger.warning(f"Metadata cleanup warning (safe to ignore if new file): {e}")

    # 1. OCR (Mistral)
    raw_markdown = await mistral_client.ocr_pdf(file_path)
    
    # Save raw markdown for debugging
    debug_path = f"data/processed_md/{base_name}.md"
    with open(debug_path, "w", encoding="utf-8") as f:
        f.write(raw_markdown)
    logger.info(f"Raw markdown saved to {debug_path}")

    # 2. Cleaning
    metadata = cleaner.extract_metadata(raw_markdown)
    clean_markdown = cleaner.remove_noise(raw_markdown)
    
    # 3. Splitting
    chunks = splitter.split_text(clean_markdown)
    
    # Add metadata to all chunks
    for chunk in chunks:
        chunk.metadata.update(metadata)
        chunk.metadata["source"] = base_name

    logger.info(f"Generated {len(chunks)} chunks from {base_name}")
    
    # 4. Storage (Vector DB)
    logger.info("Saving chunks to Vector DB...")
    vector_db.add_documents(chunks)
    logger.info("Ingestion complete!")
    
    return chunks

# Main execution for testing
if __name__ == "__main__":
    import asyncio
    from dotenv import load_dotenv
    load_dotenv()
    
    # setup logging
    logging.basicConfig(level=logging.INFO)
    
    test_file = "data/raw_pdfs/13.1.14 Manajemen Email.pdf"
    if os.path.exists(test_file):
        asyncio.run(run_ingestion_pipeline(test_file))
    else:
        print(f"File {test_file} not found. Please upload it first.")
