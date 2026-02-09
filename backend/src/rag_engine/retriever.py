from src.rag_engine.vector_db import vector_db
from src.rag_engine.llm_client import llm_client
from src.rag_engine.prompts import qa_prompt
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
import logging

logger = logging.getLogger(__name__)

class RAGRetriever:
    def __init__(self):
        self.vector_store = vector_db.vector_store
        self.llm = llm_client.get_llm()
        self.retriever = self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 5} # Fetch top 5 relevant chunks
        )
        
        # Build the Chain
        self.rag_chain = (
            {"context": self.retriever | self._format_docs, "question": RunnablePassthrough()}
            | qa_prompt
            | self.llm
            | StrOutputParser()
        )

    def _format_docs(self, docs):
        """Format retrieved documents for the prompt."""
        formatted_docs = []
        for doc in docs:
            source = doc.metadata.get("source", "Unknown")
            section = doc.metadata.get("Sub-Bab", "Unknown")
            content = doc.page_content
            formatted_docs.append(f"[Dokumen: {source} | Bagian: {section}]\n{content}")
        
        return "\n\n---\n\n".join(formatted_docs)

    def ask(self, query: str):
        """
        Main function to answer user questions using RAG.
        Returns dict: {"answer": str, "source_documents": list}
        """
        logger.info(f"Processing query: {query}")
        try:
            # 1. Retrieve docs
            docs = self.retriever.get_relevant_documents(query)
            
            # 2. Format context
            context = self._format_docs(docs)
            
            # 3. Generate answer
            answer = self.rag_chain.invoke(query)
            
            # 4. Return structured response
            return {
                "answer": answer,
                "source_documents": [doc.metadata for doc in docs]
            }
        except Exception as e:
            logger.error(f"RAG Chain failed: {e}")
            return {
                "answer": "Maaf, terjadi kesalahan sistem saat memproses pertanyaan Anda.",
                "source_documents": []
            }

rag_engine = RAGRetriever()
