
import numpy as np

from document_loader import load_documents
from document_chunker import chunk_documents
from embedding_service import generate_embeddings


class SemanticSearch:

    def __init__(self):

        documents = load_documents()

        self.chunks = chunk_documents(documents)

        texts = [
            chunk["content"]
            for chunk in self.chunks
        ]

        self.embeddings = generate_embeddings(texts)

    def search(self, query, top_k=3):

        query_embedding = generate_embeddings(
            [query]
        )[0]

        scores = np.dot(
            self.embeddings,
            query_embedding
        )

        top_indices = np.argsort(scores)[::-1][:top_k]

        results = []

        for index in top_indices:

            chunk = self.chunks[index]

            results.append({
                "chunk_id": chunk["chunk_id"],
                "source": chunk["source"],
                "heading": chunk["heading"],
                "content": chunk["content"],
                "score": float(scores[index])
            })

        return results


if __name__ == "__main__":

    search_engine = SemanticSearch()

    while True:

        query = input("\nEnter your question: ")

        if query.lower() == "exit":
            break

        results = search_engine.search(query)

        for result in results:

            print("\n--------------------")
            print("Source:", result["source"])
            print("Heading:", result["heading"])
            print("Score:", round(result["score"], 3))
            print("Content:", result["content"])
