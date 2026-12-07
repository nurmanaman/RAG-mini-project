"""Load and split Indonesian animal, fish, and plant quarantine sources."""

from pathlib import Path

from .dataset import load_outbreak_records, outbreak_records_to_documents

POLICY_SOURCES = {
    "UU_21_2019_Karantina.pdf":
        "https://jdih.karantinaindonesia.go.id/document/273/download",
    "PP_29_2023_Pelaksanaan.pdf":
        "https://jdih.karantinaindonesia.go.id/document/319/download",
    "Perbarantin_2_2025_Jenis_HPHK_HPIK_OPTK.pdf":
        "https://peraturan.go.id/files/perbarantin-no-2-tahun-2025.pdf",
}


def split_documents(documents, tokenizer, chunk_size=96, chunk_overlap=16):
    """Split documents by the embedding model's tokenizer."""
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    if not 0 <= chunk_overlap < chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")
    splitter = RecursiveCharacterTextSplitter.from_huggingface_tokenizer(
        tokenizer, chunk_size=chunk_size, chunk_overlap=chunk_overlap,
    )
    return splitter.split_documents(documents)


def read_quarantine_corpus(policy_paths, dataset_path, tokenizer):
    """Read policy PDF pages and outbreak records, retaining source metadata."""
    from langchain_core.documents import Document
    from pypdf import PdfReader

    paths = [Path(path) for path in policy_paths]
    if not paths:
        raise ValueError("Tambahkan minimal satu PDF kebijakan karantina.")

    documents = []
    for path in paths:
        if not path.is_file() or path.suffix.lower() != ".pdf":
            raise ValueError(f"File kebijakan harus berupa PDF yang tersedia: {path.name}")
        source_url = POLICY_SOURCES.get(path.name, "")
        pages = []
        for page_number, page in enumerate(PdfReader(path).pages, 1):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append(Document(
                    page_content=text,
                    metadata={
                        "title": path.stem,
                        "source_url": f"{source_url}#page={page_number}" if source_url else source_url,
                        "page_number": page_number,
                        "source_type": "policy",
                    },
                ))
        if not pages:
            raise ValueError(
                f"Tidak ada teks yang dapat diekstrak dari {path.name}; gunakan PDF yang memiliki teks."
            )
        documents.extend(pages)

    records = load_outbreak_records(Path(dataset_path))
    documents.extend(outbreak_records_to_documents(records))
    chunks = split_documents(documents, tokenizer)
    if not chunks:
        raise ValueError("Tidak ada teks yang dapat diindeks.")
    for number, chunk in enumerate(chunks, 1):
        chunk.metadata["chunk_id"] = f"quarantine/{number}"
    return chunks
