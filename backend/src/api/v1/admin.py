from fastapi import APIRouter, UploadFile, File, BackgroundTasks, HTTPException
from src.ingestion.pipeline import run_ingestion_pipeline
import shutil
import os
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

UPLOAD_DIR = "data/raw_pdfs"
os.makedirs(UPLOAD_DIR, exist_ok=True)

async def _background_ingestion(file_path: str):
    logger.info(f"Starting background ingestion for {file_path}")
    try:
        await run_ingestion_pipeline(file_path)
    except Exception as e:
        logger.error(f"Ingestion failed for {file_path}: {e}")

from src.core.file_registry import file_registry

@router.post("/upload")
async def upload_file(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    """
    Upload PDF and trigger background ingestion.
    Checks for duplicate content using SHA-256 hash.
    """
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    # 1. Read content and check hash
    try:
        content = await file.read()
        file_hash = file_registry.calculate_hash(content)
        
        duplicate_source = file_registry.check_duplicate(file_hash, file.filename)
        if duplicate_source:
             raise HTTPException(
                status_code=409, 
                detail=f"Content duplicate detected! This file is identical to '{duplicate_source}'."
            )
            
        # 2. Save file
        with open(file_path, "wb") as buffer:
            buffer.write(content)
            
        # 3. Register Hash
        file_registry.register_file(file_hash, file.filename)
            
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Failed to process file: {e}")
        raise HTTPException(status_code=500, detail="Failed to process file")

    # Trigger ingestion in background
    background_tasks.add_task(_background_ingestion, file_path)
    
    return {"message": f"File {file.filename} uploaded successfully. Ingestion started in background."}

@router.delete("/delete/{filename}")
async def delete_file(filename: str):
    """
    Delete a document: Remove file, Vectors, and Registry entry.
    """
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    # 1. Remove from Disk
    if os.path.exists(file_path):
        os.remove(file_path)
    else:
        logger.warning(f"File {filename} not found on disk, but proceeding to try delete vectors.")

    # 2. Remove from Vector DB
    try:
        from src.rag_engine.vector_db import vector_db
        vector_db.delete_document(filename)
    except Exception as e:
        logger.error(f"Failed to delete vectors for {filename}: {e}")
    
    # 3. Remove from Registry
    try:
        file_registry.unregister_file(filename)
    except Exception as e:
        logger.error(f"Failed to unregister {filename}: {e}")
        
    return {"message": f"Document {filename} deleted successfully"}

@router.get("/list_docs")
async def list_docs():
    """
    List uploaded documents.
    """
    docs = []
    if os.path.exists(UPLOAD_DIR):
        for f in os.listdir(UPLOAD_DIR):
            if f.endswith('.pdf'):
                # Basic metadata from file stats
                file_path = os.path.join(UPLOAD_DIR, f)
                stats = os.stat(file_path)
                docs.append({
                    "id": f, # Use filename as ID for simplicity
                    "title": f,
                    "type": "SOP", # Default
                    "division": "General",
                    "classification": "Public",
                    "date": "2024-01-01" # Placeholder, or use os.path.getmtime
                })
    return {"documents": docs}
