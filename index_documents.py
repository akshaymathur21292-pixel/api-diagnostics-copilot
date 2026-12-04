
from document_loader import load_documents
from document_chunker import chunk_documents
from vector_store import VectorStore


def index_documents():

    documents = load_documents()

    chunks = chunk_documents(documents)

    store = VectorStore()

    store.index_chunks(chunks)

    print(f"Documents loaded: {len(documents)}")
    print(f"Chunks indexed: {len(chunks)}")
    print(f"Total stored chunks: {store.count()}")


if __name__ == "__main__":

    index_documents()
