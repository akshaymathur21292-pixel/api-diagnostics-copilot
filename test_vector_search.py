
from vector_store import VectorStore


store = VectorStore()

print(f"Stored chunks: {store.count()}")

while True:

    query = input("\nEnter your question: ")

    if query.lower() == "exit":
        break

    results = store.search(query)

    for result in results:

        print("\n--------------------")
        print("Source:", result["source"])
        print("Heading:", result["heading"])
        print("Score:", round(result["score"], 3))
        print("Content:", result["content"])
