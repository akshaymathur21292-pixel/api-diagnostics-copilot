
import chromadb

from pathlib import Path

from embedding_service import generate_embeddings


from app_config import VECTOR_DB_PATH

DB_PATH = VECTOR_DB_PATH

COLLECTION_NAME = "api_documentation"


class VectorStore:

    def __init__(self):

        self.client = chromadb.PersistentClient(
            path=str(DB_PATH)
        )

        self.collection = (
            self.client.get_or_create_collection(
                name=COLLECTION_NAME,
                embedding_function=None,
                configuration={
                    "hnsw": {
                        "space": "cosine"
                    }
                }
            )
        )

    def index_chunks(self, chunks):

        if not chunks:
            return

        texts = [
            chunk["content"]
            for chunk in chunks
        ]

        embeddings = generate_embeddings(texts)

        self.collection.upsert(
            ids=[
                chunk["chunk_id"]
                for chunk in chunks
            ],
            documents=texts,
            embeddings=embeddings.tolist(),
            metadatas=[
                {
                    "source": chunk["source"],
                    "heading": chunk["heading"]
                }
                for chunk in chunks
            ]
        )



    def search(self, query, top_k=3, min_score=None):

        count = self.collection.count()

        if count == 0:
            return []

        query_embedding = generate_embeddings([query])[0]

        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=min(top_k, count),
            include=["documents", "metadatas", "distances"]
        )

        matches = []

        for i, chunk_id in enumerate(results["ids"][0]):

            metadata = results["metadatas"][0][i]
            distance = results["distances"][0][i]

            score = 1 - distance

            if min_score is not None and score < min_score:
                continue

            matches.append({
                "chunk_id": chunk_id,
                "source": metadata["source"],
                "heading": metadata["heading"],
                "content": results["documents"][0][i],
                "score": score
            })

        return matches



    def count(self):

        return self.collection.count()
