"""Run the Indonesian animal, fish, and plant quarantine assistant."""

import os
from pathlib import Path

from src.embeddings import get_embeddings, get_tokenizer
from src.generation import build_chain, make_generator
from src.ingestion import read_quarantine_corpus
from src.pipeline import ask
from src.retrieval import QuestionInputError
from src.vector_store import create_vector_store, index_documents


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_POLICY_DIR = ROOT / "data" / "policies"
DEFAULT_DATASET_PATH = ROOT / "data" / "datasets" / "animal_disease_outbreaks.csv"


def resolve_project_path(value):
    path = Path(value).expanduser()
    return path if path.is_absolute() else ROOT / path


def configured_policy_paths():
    configured = os.getenv("QUARANTINE_POLICY_PDFS", "").strip()
    if not configured:
        return sorted(DEFAULT_POLICY_DIR.glob("*.pdf"))
    values = [value.strip() for value in configured.split("|")]
    if any(not value for value in values):
        raise SystemExit("QUARANTINE_POLICY_PDFS harus berisi path PDF yang dipisahkan dengan |.")
    return [resolve_project_path(value) for value in values]


def configured_dataset_path():
    configured = os.getenv("QUARANTINE_DATASET_PATH", "").strip()
    return resolve_project_path(configured) if configured else DEFAULT_DATASET_PATH


def render_result(result):
    """Render either retrieved evidence or a validated answer with citations."""
    if result["mode"] == "retrieval_only":
        if not result["evidence"]:
            return "Belum ditemukan kutipan yang relevan di sumber yang tersedia."
        sections = [
            "Mode pencarian lokal: jawaban berikut adalah kutipan sumber, bukan kesimpulan model."
        ]
        for document in result["evidence"]:
            metadata = document.metadata
            page = metadata.get("page_number")
            label = metadata["title"] + (f", halaman {page}" if page else "")
            url = metadata.get("source_url", "")
            heading = f"[{label}]({url})" if url else label
            sections.append(f"**{heading}**\n\n{document.page_content}")
        return "\n\n---\n\n".join(sections)

    if result["status"] == "insufficient_evidence":
        return "Sumber yang ditemukan belum cukup untuk menjawab pertanyaan ini."

    sections = [result["answer"]]
    sources = []
    for citation in result["citations"]:
        page = citation.get("page_number")
        label = citation["title"] + (f", halaman {page}" if page else "")
        url = citation.get("source_url", "")
        sources.append(f"- [{label}]({url})" if url else f"- {label}")
    if sources:
        sections.append("**Sumber**\n" + "\n".join(dict.fromkeys(sources)))
    return "\n\n".join(sections)


def main():
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env", override=False)
    policy_paths = configured_policy_paths()
    dataset_path = configured_dataset_path()
    if not policy_paths:
        raise SystemExit(
            "Tidak ada PDF kebijakan. Atur QUARANTINE_POLICY_PDFS atau letakkan PDF di data/policies."
        )
    missing_pdfs = [path for path in policy_paths if not path.is_file()]
    if missing_pdfs:
        missing = ", ".join(str(path) for path in missing_pdfs)
        raise SystemExit(f"PDF kebijakan tidak ditemukan: {missing}")
    if not dataset_path.is_file():
        raise SystemExit(f"Dataset wabah penyakit hewan tidak ditemukan: {dataset_path}.")

    run_live = os.getenv("QUARANTINE_RUN_LIVE", "false").strip().lower()
    if run_live not in {"true", "false"}:
        raise SystemExit("QUARANTINE_RUN_LIVE harus bernilai true atau false.")
    generator = None
    if run_live == "true":
        model_id = os.getenv("LLM_MODEL", "").strip()
        api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
        if not model_id or not api_key:
            raise SystemExit("Isi LLM_MODEL dan OPENROUTER_API_KEY di .env, atau set QUARANTINE_RUN_LIVE=false.")
        generator = make_generator(build_chain(model_id, api_key), include_sources=True)

    os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    import gradio as gr

    tokenizer = get_tokenizer()
    documents = read_quarantine_corpus(
        policy_paths, dataset_path, tokenizer,
    )
    store = create_vector_store(get_embeddings())
    try:
        count = index_documents(store, documents, tokenizer)
        print(f"Indeks lokal siap dengan {count} kutipan kebijakan dan dataset.")

        def respond(question, history):
            try:
                result = ask(question, store, tokenizer, generate=generator, k=5)
            except QuestionInputError as error:
                return str(error)
            return render_result(result)

        app = gr.ChatInterface(
            fn=respond,
            title="Asisten Kebijakan Karantina",
            description=(
                "Tanya regulasi karantina hewan, ikan, dan tumbuhan Indonesia. "
                "Mode lokal menampilkan kutipan; generasi OpenRouter hanya aktif "
                "jika QUARANTINE_RUN_LIVE=true. Dataset memuat laporan wabah bersumber "
                "dan bertanggal, bukan status real-time atau statistik tindakan karantina."
            ),
            examples=[
                "Apa saja penyakit hewan yang paling banyak dilaporkan?",
                "Negara mana saja yang melaporkan kejadian African Swine Fever?",
                "Tampilkan laporan influenza unggas H5N1 beserta lokasi dan tanggal lapornya.",
                "Negara mana saja yang melaporkan wabah African Swine Fever, dan tindakan karantina apa yang perlu dilakukan apabila terdapat pemasukan media pembawa dari negara-negara tersebut ke Indonesia berdasarkan UU 21/2019 dan PP 29/2023?",
            ],
            flagging_mode="never",
            save_history=False,
            concurrency_limit=1,
        )
        app.launch(server_name="127.0.0.1", share=False, show_error=True)
    finally:
        store.client.close()


if __name__ == "__main__":
    main()
