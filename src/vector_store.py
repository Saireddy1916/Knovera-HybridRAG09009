import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS

from src.document_loader import load_all_documents
from src.preprocessing import preprocess_documents
from src.chunking import chunk_documents
from src.embeddings import get_embedding_model

load_dotenv()


# 1. Load configuration

VECTORSTORE_PATH = Path(os.getenv("VECTORSTORE_PATH", "vectorstore"))

TOP_K = int(os.getenv("TOP_K", "5"))


# 2. Create FAISS vector database


def create_vector_store(chunks):

    if not chunks:
        raise ValueError("No chunks available for indexing.")

    embedding_model = get_embedding_model()

    print("Creating FAISS vector database...")

    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embedding_model,
        ids=[chunk.metadata["chunk_id"] for chunk in chunks],
    )

    return vector_store


# 3. Save vector database locally


def save_vector_store(vector_store):

    VECTORSTORE_PATH.mkdir(parents=True, exist_ok=True)

    vector_store.save_local(str(VECTORSTORE_PATH))

    print("Vector database saved successfully.")
    print("Location:", VECTORSTORE_PATH.resolve())


# 4. Perform similarity search


def search_documents(vector_store, query, k=TOP_K):

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if k < 1:
        raise ValueError("Top K must be positive.")

    results = vector_store.similarity_search_with_score(query=query, k=k)

    return results


# 5. Build complete indexing pipeline


def build_vector_store():

    documents = load_all_documents()

    cleaned_documents = preprocess_documents(documents)

    chunks = chunk_documents(cleaned_documents)

    vector_store = create_vector_store(chunks)

    save_vector_store(vector_store)

    print("\nVECTOR DATABASE REPORT")
    print("-" * 50)

    print("Total documents:", len(documents))
    print("Total chunks:", len(chunks))
    print("Indexed vectors:", vector_store.index.ntotal)
    print("Vector dimensions:", vector_store.index.d)

    return vector_store


# 6. Test the vector database

if __name__ == "__main__":
    vector_store = build_vector_store()

    query = "What are the standard employee working hours?"

    results = search_documents(vector_store, query, k=3)

    print("\nSEMANTIC SEARCH RESULTS")
    print("=" * 60)

    print("Question:", query)

    for rank, (document, score) in enumerate(results, start=1):
        print("\nRank:", rank)
        print("Source:", document.metadata["source"])
        print("Page:", document.metadata.get("page", "N/A"))
        print("Distance:", round(float(score), 4))
        print("Content:", document.page_content)

        print("-" * 60)

    print("\nSUCCESS: FAISS vector database created.")
