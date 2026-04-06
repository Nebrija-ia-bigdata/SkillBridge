from typing import Dict, Any, List

from .chunking import chunk_text
from .retriever import RAGRetriever


class SkillBridgeRAGService:
    def __init__(
        self,
        persist_directory: str = "./.chroma",
        collection_name: str = "skillbridge_docs",
    ):
        self.retriever = RAGRetriever(
            persist_directory=persist_directory,
            collection_name=collection_name,
        )

    def index_cv_text(
        self,
        cv_text: str,
        source_id: str = "cv_main",
        chunk_size: int = 900,
        overlap: int = 120,
    ) -> int:
        "Intext content into fragments"
        chunks = chunk_text(cv_text, chunk_size=chunk_size, overlap=overlap)
        if not chunks:
            return 0

        documents: List[Dict[str, Any]] = []
        for i, text_chunk in enumerate(chunks):
            documents.append(
                {
                    "id": f"{source_id}_chunk_{i}",
                    "text": text_chunk,
                    "metadata": {
                        "source_id": source_id,
                        "chunk_index": i,
                        "doc_type": "cv",
                    },
                }
            )

        return self.retriever.index_documents(documents)

    def get_context_for_question(self, question: str, top_k: int = 4) -> Dict[str, Any]:
        "Recover relevant context for a question based on indexed CV content."
        hits = self.retriever.retrieve_context(question, top_k=top_k)
        context_blocks = [hit["text"] for hit in hits if hit.get("text")]
        context = "\n\n---\n\n".join(context_blocks)

        return {
            "context": context,
            "sources": hits,
        }
