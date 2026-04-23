import os

class RAGSystem:
    def __init__(self, pdf_path):
        self.pdf_path = pdf_path
        self.docs = []
        self.retriever = None
        self._load(pdf_path)

    def _load(self, pdf_path):
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        try:
            import pdfplumber
            from langchain_core.documents import Document
            from langchain_community.retrievers import TFIDFRetriever
            from langchain_text_splitters import RecursiveCharacterTextSplitter

            docs = []
            with pdfplumber.open(pdf_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    text = page.extract_text()
                    if text and text.strip():
                        docs.append(Document(
                            page_content=text.strip(),
                            metadata={"page": i + 1, "source": pdf_path}
                        ))

            if not docs:
                raise RuntimeError(
                    "No text could be extracted from this PDF. "
                    "It may be a scanned/image-only document."
                )

            splitter = RecursiveCharacterTextSplitter(
                chunk_size=500,
                chunk_overlap=50
            )
            self.docs = splitter.split_documents(docs)
            self.retriever = TFIDFRetriever.from_documents(self.docs, k=3)

        except RuntimeError:
            raise
        except Exception as e:
            raise RuntimeError(f"RAG system failed to initialize: {e}")

    def query(self, query_text, k=3):
        if self.retriever is None:
            raise RuntimeError("Retriever not initialized.")
        try:
            results = self.retriever.get_relevant_documents(query_text)
            return results[:k]
        except Exception as e:
            raise RuntimeError(f"Query failed: {e}")