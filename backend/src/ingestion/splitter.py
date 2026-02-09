from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from langchain_core.documents import Document as LangChainDocument

class SOPTextSplitter:
    def __init__(self):
        # We split based on the logical structure of the SOP
        self.headers_to_split_on = [
            ("#", "Bab"),
            ("##", "Sub-Bab"),
            ("###", "Poin"),
        ]
        self.markdown_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=self.headers_to_split_on)
        
        # Recursive splitter for chunks that are still too large
        self.recursive_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )

    def split_text(self, text: str) -> list[LangChainDocument]:
        # 1. Structural Split (Keep "V. PROSEDUR KERJA" together if possible)
        md_docs = self.markdown_splitter.split_text(text)
        
        # 2. Refined Split (If chunks are too big)
        final_docs = []
        for doc in md_docs:
            if len(doc.page_content) > 2000:
                sub_chunks = self.recursive_splitter.split_documents([doc])
                final_docs.extend(sub_chunks)
            else:
                final_docs.append(doc)
                
        return final_docs

splitter = SOPTextSplitter()
