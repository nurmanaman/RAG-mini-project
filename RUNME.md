# Menjalankan Asisten Kebijakan Karantina

Jalankan semua perintah dari folder `RAG-Mini-Project`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m ensurepip --upgrade
python -m pip install -r requirements.txt
```

Jika `.env` belum ada:

```powershell
Copy-Item .env.example .env
```

Mode default `QUARANTINE_RUN_LIVE=false` memakai embedding lokal dan Qdrant dalam memori,
tanpa API key atau pengiriman pertanyaan ke layanan LLM. Jalankan:

```powershell
python -m frontend.quarantine
```

Startup pertama mengunduh model embedding dan membuat indeks lokal, jadi
tunggu sampai terminal menampilkan jumlah kutipan dan URL Gradio. Buka
`http://127.0.0.1:7860`. Tekan Ctrl+C di terminal untuk menghentikan aplikasi.

Untuk jawaban generatif, isi `LLM_MODEL` dan `OPENROUTER_API_KEY` di `.env`,
lalu ubah `QUARANTINE_RUN_LIVE=true` dan mulai ulang aplikasi. Pertanyaan dan kutipan
hasil retrieval akan dikirim ke OpenRouter.

Lihat [README](README.md) untuk dataset, kebijakan, sumber resmi, dan batasan.
