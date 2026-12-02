import hashlib
import os

from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.document_loader import load_all_documents
from src.preprocessing import preprocess_documents

load_dotenv()

# 1. Load configuration
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))


# 2. Create text splitter
def create_text_splitter():

    if not 0 <= CHUNK_OVERLAP < CHUNK_SIZE:
        raise ValueError("Chunk overlap must be smaller than chunk size.")

    return RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
        add_start_index=True,
    )


# 3. Split documents into chunks
def chunk_documents(documents):

    if not documents:
        raise ValueError("No documents available for chunking.")

    splitter = create_text_splitter()

    chunks = splitter.split_documents(documents)

    for index, chunk in enumerate(chunks, start=1):
        source = chunk.metadata.get("source", "unknown")
        page = chunk.metadata.get("page", 0)
        start = chunk.metadata.get("start_index", 0)

        # Generate deterministic chunk ID
        identity = f"{source}|{page}|{start}|{chunk.page_content}"

        chunk_id = hashlib.sha256(identity.encode("utf-8")).hexdigest()

        chunk.metadata["chunk_id"] = chunk_id
        chunk.metadata["chunk_number"] = index
        chunk.metadata["chunk_size"] = len(chunk.page_content)

    return chunks


# 4. Display chunking report
def display_chunking_report(documents, chunks):

    print("\n" + "=" * 60)
    print("KNOWLEDGEMIND AI - CHUNKING REPORT")
    print("=" * 60)

    print(f"Original documents: {len(documents)}")
    print(f"Total chunks: {len(chunks)}")
    print(f"Configured chunk size: {CHUNK_SIZE}")
    print(f"Configured overlap: {CHUNK_OVERLAP}")

    if chunks:
        average_size = sum(len(chunk.page_content) for chunk in chunks) / len(chunks)

        print(f"Average chunk size: {average_size:.2f}")

    for chunk in chunks:
        print("\n" + "-" * 60)

        print("Chunk:", chunk.metadata["chunk_number"])
        print("Source:", chunk.metadata["source"])
        print("Chunk ID:", chunk.metadata["chunk_id"])
        print("Size:", chunk.metadata["chunk_size"])
        print("Content:", chunk.page_content[:200])

    print("\n" + "=" * 60)


# 5. Execute complete pipeline
if __name__ == "__main__":
    documents = load_all_documents()

    cleaned_documents = preprocess_documents(documents)

    chunks = chunk_documents(cleaned_documents)

    display_chunking_report(cleaned_documents, chunks)

    if chunks:
        print("SUCCESS: Document chunking completed.")
    else:
        raise RuntimeError("No chunks generated.")
