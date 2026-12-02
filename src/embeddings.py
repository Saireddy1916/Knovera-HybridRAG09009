import os
from functools import lru_cache

from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings

from src.document_loader import load_all_documents
from src.preprocessing import preprocess_documents
from src.chunking import chunk_documents

load_dotenv()


# 1. Load embedding configuration

MODEL_NAME = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")

DEVICE = os.getenv("EMBEDDING_DEVICE", "cpu")

BATCH_SIZE = int(os.getenv("EMBEDDING_BATCH_SIZE", "16"))


# 2. Initialize the embedding model


@lru_cache(maxsize=1)
def get_embedding_model():

    print(f"Loading embedding model: {MODEL_NAME}")

    model = HuggingFaceEmbeddings(
        model_name=MODEL_NAME,
        model_kwargs={"device": DEVICE},
        encode_kwargs={"normalize_embeddings": True, "batch_size": BATCH_SIZE},
        query_encode_kwargs={
            "normalize_embeddings": True,
            "prompt": ("Represent this sentence for searching relevant passages: "),
        },
    )

    return model


# 3. Generate document embeddings


def generate_embeddings(chunks):

    if not chunks:
        raise ValueError("No chunks available.")

    model = get_embedding_model()

    texts = [chunk.page_content for chunk in chunks]

    vectors = model.embed_documents(texts)

    return vectors


# 4. Generate query embeddings


def generate_query_embedding(query):

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    model = get_embedding_model()

    return model.embed_query(query)


# 5. Calculate cosine similarity
# Vectors are already normalized.


def cosine_similarity(vector1, vector2):

    if len(vector1) != len(vector2):
        raise ValueError("Vector dimensions do not match.")

    return sum(a * b for a, b in zip(vector1, vector2))


# 6. Test the complete embedding pipeline

if __name__ == "__main__":
    documents = load_all_documents()

    cleaned_documents = preprocess_documents(documents)

    chunks = chunk_documents(cleaned_documents)

    vectors = generate_embeddings(chunks)

    print("\n" + "=" * 60)
    print("KNOWLEDGEMIND AI - EMBEDDING REPORT")
    print("=" * 60)

    print("Model:", MODEL_NAME)
    print("Device:", DEVICE)
    print("Total chunks:", len(chunks))
    print("Total embeddings:", len(vectors))
    print("Embedding dimensions:", len(vectors[0]))

    print("\nFirst 10 vector values:")
    print(vectors[0][:10])

    # Test semantic similarity

    query = "How many annual leave days do employees receive?"

    query_vector = generate_query_embedding(query)

    scores = [cosine_similarity(query_vector, vector) for vector in vectors]

    best_index = max(range(len(scores)), key=lambda index: scores[index])

    print("\nSEMANTIC SEARCH TEST")
    print("-" * 60)

    print("Question:", query)

    print("Best matching source:", chunks[best_index].metadata["source"])

    print("Similarity score:", round(scores[best_index], 4))

    print("Retrieved content:", chunks[best_index].page_content)

    print("\nSUCCESS: Embeddings generated successfully.")
