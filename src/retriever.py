import os
import re
from collections import defaultdict
from functools import lru_cache

from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from rank_bm25 import BM25Okapi

from src.embeddings import get_embedding_model
from src.vector_store import VECTORSTORE_PATH

load_dotenv()


# 1. Configuration

TOP_K = int(os.getenv("TOP_K", "5"))

RETRIEVAL_K = int(os.getenv("RETRIEVAL_K", "10"))

FAISS_WEIGHT = float(os.getenv("FAISS_WEIGHT", "0.6"))

BM25_WEIGHT = float(os.getenv("BM25_WEIGHT", "0.4"))

RRF_K = int(os.getenv("RRF_K", "60"))


# 2. Tokenize text for keyword search


def tokenize(text):

    return re.findall(r"\w+(?:-\w+)*", text.lower())


# 3. Load the saved FAISS database


@lru_cache(maxsize=1)
def load_vector_store():

    index_file = VECTORSTORE_PATH / "index.faiss"
    metadata_file = VECTORSTORE_PATH / "index.pkl"

    if not index_file.exists() or not metadata_file.exists():
        raise FileNotFoundError(
            "FAISS index not found. Run python -m src.vector_store first."
        )

    embedding_model = get_embedding_model()

    # Only load the index created locally by our application.
    vector_store = FAISS.load_local(
        str(VECTORSTORE_PATH), embedding_model, allow_dangerous_deserialization=True
    )

    print("FAISS vector database loaded.")

    return vector_store


# 4. Initialize hybrid retriever


class HybridRetriever:
    def __init__(self):

        self.vector_store = load_vector_store()

        self.documents = []

        for index in range(self.vector_store.index.ntotal):
            document_id = self.vector_store.index_to_docstore_id[index]

            document = self.vector_store.docstore.search(document_id)

            self.documents.append(document)

        if not self.documents:
            raise ValueError("No indexed documents found.")

        tokenized_documents = [tokenize(doc.page_content) for doc in self.documents]

        self.bm25 = BM25Okapi(tokenized_documents)

        print("BM25 keyword index created.")
        print("Indexed chunks:", len(self.documents))

    # 5. Semantic search using FAISS

    def semantic_search(self, query):

        return self.vector_store.similarity_search(query, k=RETRIEVAL_K)

    # 6. Keyword search using BM25

    def keyword_search(self, query):

        query_tokens = tokenize(query)

        if not query_tokens:
            return []

        scores = self.bm25.get_scores(query_tokens)

        ranked_indices = sorted(
            range(len(scores)), key=lambda index: scores[index], reverse=True
        )

        results = []

        for index in ranked_indices[:RETRIEVAL_K]:
            document = self.documents[index]

            document_tokens = set(tokenize(document.page_content))

            if document_tokens.intersection(query_tokens):
                results.append(document)

        return results

    # 7. Combine results using Reciprocal Rank Fusion

    def retrieve(self, query, top_k=TOP_K):

        if not query.strip():
            raise ValueError("Query cannot be empty.")

        if top_k < 1:
            raise ValueError("top_k must be positive.")

        semantic_results = self.semantic_search(query)

        keyword_results = self.keyword_search(query)

        scores = defaultdict(float)

        document_map = {}

        for results, weight in [
            (semantic_results, FAISS_WEIGHT),
            (keyword_results, BM25_WEIGHT),
        ]:
            for rank, document in enumerate(results, start=1):
                chunk_id = document.metadata["chunk_id"]

                scores[chunk_id] += weight / (RRF_K + rank)

                document_map[chunk_id] = document

        ranked_ids = sorted(scores, key=scores.get, reverse=True)

        return [
            {"document": document_map[chunk_id], "score": scores[chunk_id]}
            for chunk_id in ranked_ids[:top_k]
        ]


# 8. Test hybrid retrieval

if __name__ == "__main__":
    retriever = HybridRetriever()

    questions = [
        "What are the employee working hours?",
        "What is the price of ND-P02?",
        "How many annual leave days are available?",
    ]

    for question in questions:
        print("\n" + "=" * 60)

        print("QUESTION:", question)

        results = retriever.retrieve(question, top_k=3)

        for rank, result in enumerate(results, start=1):
            document = result["document"]

            print("\nRank:", rank)

            print("Source:", document.metadata["source"])

            print("Page:", document.metadata.get("page", "N/A"))

            print("Fusion score:", round(result["score"], 6))

            print("Content:", document.page_content)

            print("-" * 60)

    print("\nSUCCESS: Hybrid retrieval completed.")
