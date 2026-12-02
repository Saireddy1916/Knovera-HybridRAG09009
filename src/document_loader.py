import json
import logging
import os
from pathlib import Path

from bs4 import BeautifulSoup
from docx import Document as WordDocument
from dotenv import load_dotenv
from langchain_core.documents import Document
from pypdf import PdfReader

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

logger = logging.getLogger(__name__)

DATA_PATH = Path(os.getenv("DATA_PATH", "data"))

SUPPORTED_FORMATS = {".pdf", ".docx", ".txt", ".json", ".html"}


# 1. PDF document loader
def load_pdf(file_path):
    reader = PdfReader(file_path)
    documents = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": file_path.name,
                        "file_type": "pdf",
                        "page": page_number,
                    },
                )
            )

    return documents


# 2. DOCX document loader
def load_docx(file_path):
    doc = WordDocument(file_path)

    content = [p.text for p in doc.paragraphs]

    for table in doc.tables:
        for row in table.rows:
            content.append(" | ".join(cell.text for cell in row.cells))

    return "\n".join(content)


# 3. TXT document loader
def load_txt(file_path):
    return file_path.read_text(encoding="utf-8-sig")


# 4. JSON document loader
def load_json(file_path):
    with file_path.open("r", encoding="utf-8-sig") as file:
        data = json.load(file)

    return json.dumps(data, indent=2, ensure_ascii=False)


# 5. HTML document loader
def load_html(file_path):
    html = file_path.read_text(encoding="utf-8-sig")

    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style"]):
        tag.decompose()

    return soup.get_text(separator="\n", strip=True)


# 6. Identify file type and load document
def load_document(file_path):
    extension = file_path.suffix.lower()

    if extension == ".pdf":
        return load_pdf(file_path)

    loaders = {
        ".docx": load_docx,
        ".txt": load_txt,
        ".json": load_json,
        ".html": load_html,
    }

    loader = loaders.get(extension)

    if loader is None:
        return []

    text = loader(file_path)

    if not text.strip():
        return []

    return [
        Document(
            page_content=text,
            metadata={"source": file_path.name, "file_type": extension.lstrip(".")},
        )
    ]


# 7. Load all supported documents
def load_all_documents(data_path=DATA_PATH):
    documents = []

    if not data_path.is_dir():
        raise FileNotFoundError(f"Data folder not found: {data_path}")

    for file_path in sorted(data_path.rglob("*")):
        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in SUPPORTED_FORMATS:
            continue

        try:
            loaded = load_document(file_path)

            if loaded:
                documents.extend(loaded)
                logger.info("Loaded: %s", file_path.name)
            else:
                logger.warning("No text extracted: %s", file_path.name)

        except Exception as error:
            logger.error("Failed to load %s: %s", file_path.name, error)

    return documents


# 8. Test document ingestion
if __name__ == "__main__":
    documents = load_all_documents()

    sources = {doc.metadata["source"] for doc in documents}

    print("\n" + "=" * 50)
    print("KNOWLEDGEMIND AI - INGESTION REPORT")
    print("=" * 50)

    print(f"Files loaded: {len(sources)}")
    print(f"Document objects: {len(documents)}")

    for document in documents:
        print("\nSource:", document.metadata["source"])
        print("Metadata:", document.metadata)
        print("Preview:", document.page_content[:200])
        print("-" * 50)

    if len(sources) == 5:
        print("\nSUCCESS: All five sample files loaded.")
    else:
        print("\nWARNING: Check missing or failed files.")
