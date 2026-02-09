import logging
import chromadb
from chromadb.config import Settings
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OllamaEmbeddings
from src.core.config import settings

logger = logging.getLogger(__name__)

class VectorDBClient:
    def __init__(self):
        # 1. Setup Embedding Model (BGE-M3 via Ollama)
        logger.info("Initializing BGE-M3 Embeddings via Ollama...")
        self.embedding_function = OllamaEmbeddings(
            base_url=settings.OLLAMA_URL,
            model="bge-m3"  # User requested BGE
        )
        
        # 2. Setup ChromaDB (Persistent)
        self.persist_directory = "data/chroma_db"
        self.collection_name = "bgr_sops"
        
        self.vector_store = Chroma(
            collection_name=self.collection_name,
            embedding_function=self.embedding_function,
            persist_directory=self.persist_directory
        )
        logger.info(f"Vector DB initialized at {self.persist_directory}")

    def add_documents(self, chunks: list):
        """
        Ingests processed chunks into ChromaDB.
        """
        try:
            if not chunks:
                logger.warning("No chunks to add.")
                return
            
            # Chroma handles batching, but for safety with large updates:
            self.vector_store.add_documents(documents=chunks)
            logger.info(f"Successfully added {len(chunks)} chunks to {self.collection_name}")
            
        except Exception as e:
            logger.error(f"Failed to add documents to Vector DB: {e}")
            raise e

    def similarity_search(self, query: str, k: int = 5, filter: dict = None):
        """
        Retrieves top-k relevant documents.
        """
        return self.vector_store.similarity_search(query, k=k, filter=filter)

    def delete_collection(self):
        self.vector_store.delete_collection()
        logger.warning(f"Collection {self.collection_name} deleted!")

    def delete_document(self, filename: str):
        """
        Deletes all chunks associated with a specific filename.
        """
        try:
            logger.info(f"Deleting document vectors for source: {filename}")
            # Chroma delete by metadata filter
            # Note: We must use the underlying collection object for delete with where clause in some versions,
            # but langchain's Chroma wrapper might support it directly if we use delete(ids=None, where=...)
            # Safe way via langchain wrapper:
            self.vector_store._collection.delete(where={"source": filename})
            logger.info(f"Successfully deleted vectors for {filename}")
        except Exception as e:
            logger.error(f"Failed to delete document {filename}: {e}")
            raise e

# Create a singleton instance
vector_db = VectorDBClient()
