import hashlib
import re
import unicodedata

from langchain_core.documents import Document

from src.document_loader import load_all_documents


# 1. Clean extracted text
def clean_text(text: str) -> str:

    # Normalize Unicode characters
    text = unicodedata.normalize("NFC", text)

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove null characters
    text = text.replace("\x00", "")

    # Remove unnecessary spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove leading and trailing whitespace
    return text.strip()


# 2. Generate a unique content hash
def generate_hash(text: str) -> str:

    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# 3. Preprocess all documents
def preprocess_documents(documents):

    cleaned_documents = []
    seen_hashes = set()

    duplicate_count = 0
    empty_count = 0

    for document in documents:
        cleaned_text = clean_text(document.page_content)

        # Skip empty documents
        if not cleaned_text:
            empty_count += 1
            continue

        content_hash = generate_hash(cleaned_text)

        # Preserve source-specific citations
        document_key = (
            content_hash,
            document.metadata.get("source"),
            document.metadata.get("page"),
        )

        # Skip repeated content from the same source
        if document_key in seen_hashes:
            duplicate_count += 1
            continue

        seen_hashes.add(document_key)

        # Preserve original metadata
        metadata = document.metadata.copy()

        metadata["content_hash"] = content_hash
        metadata["character_count"] = len(cleaned_text)
        metadata["word_count"] = len(cleaned_text.split())

        cleaned_documents.append(Document(page_content=cleaned_text, metadata=metadata))

    print("\nPREPROCESSING REPORT")
    print("-" * 50)
    print(f"Original documents: {len(documents)}")
    print(f"Cleaned documents: {len(cleaned_documents)}")
    print(f"Duplicates removed: {duplicate_count}")
    print(f"Empty documents removed: {empty_count}")

    return cleaned_documents


# 4. Test the preprocessing pipeline
if __name__ == "__main__":
    documents = load_all_documents()

    cleaned_documents = preprocess_documents(documents)

    for document in cleaned_documents:
        print("\nSource:", document.metadata["source"])

        print("Characters:", document.metadata["character_count"])

        print("Words:", document.metadata["word_count"])

        print("Preview:", document.page_content[:150])

        print("-" * 50)

    if cleaned_documents:
        print("\nSUCCESS: Data preprocessing completed.")
    else:
        raise RuntimeError("No usable documents found.")
