
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)


def generate_embeddings(texts):

    embeddings = model.encode(
        texts,
        normalize_embeddings=True
    )

    return embeddings


if __name__ == "__main__":

    texts = [
        "How do I verify a webhook signature?",
        "How do I validate an HMAC signature?",
        "How do I create a payment?"
    ]

    embeddings = generate_embeddings(texts)

    print("Shape:", embeddings.shape)

    print("First embedding:")
    print(embeddings[0][:10])
