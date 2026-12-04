
import re

from document_loader import load_documents


def chunk_documents(documents):

    chunks = []

    for document in documents:

        sections = re.split(
            r"(?m)^## ",
            document["content"]
        )

        title = sections[0].strip()

        for index, section in enumerate(
            sections[1:], start=1
        ):

            heading, _, body = section.partition("\n")

            if not body.strip():
                continue

            chunks.append({
                "chunk_id": (
                    f'{document["source"]}-{index}'
                ),
                "source": document["source"],
                "heading": heading.strip(),
                "content": (
                    f"{title}\n"
                    f"{heading.strip()}\n"
                    f"{body.strip()}"
                )
            })

    return chunks


if __name__ == "__main__":

    documents = load_documents()
    chunks = chunk_documents(documents)

    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")

    for chunk in chunks:

        print(
            chunk["chunk_id"],
            "|",
            chunk["heading"]
        )
