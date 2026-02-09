import chromadb
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OllamaEmbeddings
from src.core.config import settings

def inspect_chroma():
    # Setup connection
    embedding_function = OllamaEmbeddings(
        base_url=settings.OLLAMA_URL,
        model="bge-m3"
    )
    
    vector_store = Chroma(
        collection_name="bgr_sops",
        embedding_function=embedding_function,
        persist_directory="data/chroma_db"
    )
    
    # Write results to file to avoid console encoding issues
    results = vector_store.get(limit=5)
    with open("inspection_result.txt", "w", encoding="utf-8") as f:
        f.write(f"Total Documents in DB: {len(vector_store.get()['ids'])}\n")
        f.write("-" * 50 + "\n")
        
        if results['ids']:
            for i, (doc_id, metadata, document) in enumerate(zip(results['ids'], results['metadatas'], results['documents'])):
                f.write(f"Document {i+1} ID: {doc_id}\n")
                f.write("Metadata:\n")
                for key, value in metadata.items():
                    f.write(f"  - {key}: {value}\n")
                preview = document[:100].replace('\n', ' ') + "..."
                f.write(f"Content Preview: {preview}\n")
                f.write("-" * 50 + "\n")
        else:
            f.write("Database is empty.\n")
            
    print("Inspection complete. Check inspection_result.txt")

if __name__ == "__main__":
    inspect_chroma()
