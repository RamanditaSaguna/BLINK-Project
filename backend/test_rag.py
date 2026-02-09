from src.rag_engine.retriever import rag_engine

if __name__ == "__main__":
    queries = [
        "Bagaimana prosedur pembuatan email untuk direksi?",
        "Apa itu IT Service Request?",
        "Jelaskan tentang Aplikasi MERISCA?",
        "Siapa yang menandatangani dokumen ini?", # Metadata question
        "Apa resep nasi goreng?" # Out of context question
    ]
    
    print("=== TEST RAG ENGINE (Qwen 3:8b) ===")
    
    for q in queries:
        print(f"\n❓ Pertanyaan: {q}")
        print("⏳ Sedang berpikir...")
        answer = rag_engine.ask(q)
        print(f"🤖 Jawaban:\n{answer}")
        print("-" * 50)
