import re
import time
from functools import lru_cache

from src.retriever import HybridRetriever
from src.llm import generate_response
from src.prompts import SYSTEM_PROMPT, build_user_prompt


# 1. Initialize the retriever


@lru_cache(maxsize=1)
def get_retriever():

    print("Initializing hybrid retriever...")

    return HybridRetriever()


# 2. Build document context


def build_context(results):

    context_parts = []
    sources = []

    for index, result in enumerate(results, start=1):
        document = result["document"]

        reference_id = f"S{index}"

        source = document.metadata.get("source", "Unknown")

        page = document.metadata.get("page", "N/A")

        context_parts.append(
            f"[{reference_id}]\n"
            f"Source: {source}\n"
            f"Page: {page}\n"
            f"Content: {document.page_content}"
        )

        sources.append(
            {
                "reference_id": reference_id,
                "source": source,
                "page": page,
                "chunk_id": document.metadata.get("chunk_id"),
                "retrieval_score": round(float(result["score"]), 6),
            }
        )

    return "\n\n".join(context_parts), sources


# 3. Complete RAG pipeline


def ask_question(question):

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    if len(question) > 2000:
        raise ValueError("Question is too long.")

    start_time = time.perf_counter()

    retriever = get_retriever()

    print("Searching relevant documents...")

    results = retriever.retrieve(question)

    fallback = "I could not find sufficient information in the available documents."

    answer = fallback
    cited_sources = []

    if results:
        context, sources = build_context(results)

        user_prompt = build_user_prompt(question, context)

        print("Generating answer using Azure OpenAI...")

        generated_answer = generate_response(SYSTEM_PROMPT, user_prompt)

        cited_ids = set(re.findall(r"\[(S\d+)\]", generated_answer))

        valid_ids = {source["reference_id"] for source in sources}

        if cited_ids and cited_ids.issubset(valid_ids):
            answer = generated_answer

            cited_sources = [
                source for source in sources if source["reference_id"] in cited_ids
            ]

    return {
        "question": question,
        "answer": answer,
        "sources": cited_sources,
        "response_time_seconds": round(time.perf_counter() - start_time, 2),
    }


# 4. Interactive chatbot


def main():

    print("=" * 60)
    print("KNOWLEDGEMIND AI - ENTERPRISE RAG ASSISTANT")
    print("=" * 60)

    print("Ask questions about your company documents.")
    print("Type 'exit' to close the chatbot.")

    while True:
        question = input("\nYou: ").strip()

        if question.lower() in {"exit", "quit"}:
            print("Thank you for using KnowledgeMind AI.")
            break

        if not question:
            continue

        try:
            result = ask_question(question)

            print("\nKnowledgeMind AI:")
            print(result["answer"])

            print("\nSources:")

            for source in result["sources"]:
                print(
                    f"[{source['reference_id']}] "
                    f"{source['source']} "
                    f"| Page: {source['page']}"
                )

            print("\nResponse time:", result["response_time_seconds"], "seconds")

        except Exception as error:
            print(f"ERROR: {type(error).__name__}")

            print("Unable to process the question.")


# 5. Start the application

if __name__ == "__main__":
    main()
