"""Qdrant collections for quarantine retrieval in memory or in Qdrant Cloud."""
from hashlib import sha256
from urllib.parse import urlsplit
from uuid import NAMESPACE_URL, uuid5
from .embeddings import DIMENSIONS, MODEL_NAME, check_tokens

COLLECTION = "quarantine_local"


def create_vector_store(embeddings):
    """Create an in-memory collection that is discarded when Python exits."""
    from qdrant_client import QdrantClient, models
    from langchain_qdrant import QdrantVectorStore

    client = QdrantClient(":memory:")
    client.create_collection(collection_name=COLLECTION, vectors_config=models.VectorParams(
        size=DIMENSIONS, distance=models.Distance.COSINE))
    return QdrantVectorStore(client=client, collection_name=COLLECTION, embedding=embeddings)


def create_remote_vector_store(host, api_key, embeddings, documents):
    """Prepare a Qdrant Cloud collection for the supplied corpus."""
    from langchain_qdrant import QdrantVectorStore
    from qdrant_client import QdrantClient, models
    from qdrant_client.http.exceptions import UnexpectedResponse

    host = host.strip().rstrip("/")
    if host and "://" not in host:
        host = "https://" + host
    parsed = urlsplit(host)
    # Pastikan API key hanya dikirim ke endpoint HTTPS Qdrant Cloud.
    if (parsed.scheme != "https" or not parsed.hostname
            or not parsed.hostname.endswith(".cloud.qdrant.io")
            or parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment):
        raise ValueError("QDRANT_HOST harus berupa endpoint HTTPS Qdrant Cloud.")

    # Nama model embedding dan isi kutipan menentukan koleksi yang digunakan.
    digest = sha256(MODEL_NAME.encode())
    for document in documents:
        digest.update(document.model_dump_json().encode())
    collection = "quarantine_policy_" + digest.hexdigest()
    client = QdrantClient(url=host, api_key=api_key, timeout=15)
    try:
        if not client.collection_exists(collection):
            try:
                client.create_collection(collection, models.VectorParams(
                    size=DIMENSIONS, distance=models.Distance.COSINE))
            except UnexpectedResponse:
                if not client.collection_exists(collection):
                    raise
        return QdrantVectorStore(client=client, collection_name=collection, embedding=embeddings)
    except Exception:
        client.close()
        raise


def index_documents(store, documents, tokenizer, *, reuse_complete=False):
    """Indeks kutipan dengan ID stabil. Pakai ulang hanya koleksi yang namanya terikat ke isi korpus."""
    if not documents:
        raise ValueError("No documents to index.")
    ids = [d.metadata["chunk_id"] for d in documents]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate passage IDs.")
    for document in documents:
        check_tokens(document.page_content, tokenizer)
    collection = getattr(store, "collection_name", COLLECTION)
    if reuse_complete and store.client.count(collection_name=collection, exact=True).count == len(documents):
        return len(documents)
    # Ubah ID kutipan menjadi UUID yang sama setiap kali agar pengindeksan ulang tidak menduplikasi data.
    point_ids = [str(uuid5(NAMESPACE_URL, passage_id)) for passage_id in ids]
    store.add_documents(documents, ids=point_ids)
    count = store.client.count(collection_name=collection, exact=True).count
    if count != len(documents):
        raise ValueError("Unexpected index size; create a fresh collection for a changed corpus.")
    return count
