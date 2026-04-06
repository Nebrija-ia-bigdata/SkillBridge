from typing import List, Dict, Any
from importlib import import_module


class RAGRetriever:
    """Pequeno wrapper de ChromaDB para indexar y recuperar contexto textual."""

    def __init__(
        self,
        persist_directory: str = "./.chroma",
        collection_name: str = "skillbridge_docs",
        embedding_model: str = "all-MiniLM-L6-v2",
    ):
        chromadb = import_module("chromadb")
        embedding_functions = import_module("chromadb.utils.embedding_functions")

        self.client = chromadb.PersistentClient(path=persist_directory)
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=embedding_model
        )
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"},
        )

    def index_documents(self, documents: List[Dict[str, Any]]) -> int:
        """Indexa documentos en ChromaDB.

        Cada item debe incluir:
        - id: identificador unico
        - text: contenido textual
        - metadata: diccionario opcional
        """
        if not documents:
            return 0

        ids = []
        texts = []
        metadatas = []

        for doc in documents:
            doc_id = str(doc["id"])
            text = str(doc["text"])
            metadata = doc.get("metadata", {})

            ids.append(doc_id)
            texts.append(text)
            metadatas.append(metadata)

        self.collection.upsert(ids=ids, documents=texts, metadatas=metadatas)
        return len(ids)

    def retrieve_context(self, query: str, top_k: int = 4) -> List[Dict[str, Any]]:
        """Recupera los fragmentos mas relevantes para una consulta."""
        results = self.collection.query(query_texts=[query], n_results=top_k)

        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]
        ids = results.get("ids", [[]])[0]

        output = []
        for idx, text in enumerate(docs):
            output.append(
                {
                    "id": ids[idx] if idx < len(ids) else None,
                    "text": text,
                    "metadata": metas[idx] if idx < len(metas) else {},
                    "distance": distances[idx] if idx < len(distances) else None,
                }
            )

        return output
