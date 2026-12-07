# Mulai Asisten Kebijakan Karantina

Proyek ini menjawab pertanyaan umum tentang karantina hewan, ikan, dan
tumbuhan di Indonesia menggunakan dokumen resmi dan pencarian RAG lokal.

1. Ikuti [petunjuk menjalankan](RUNME.md) atau [README](README.md).
2. Dokumen hukum dan dataset sumber sudah disediakan di folder `data`.
3. Jalankan `python -m frontend.quarantine`, lalu buka
   `http://127.0.0.1:7860`.

Mode default hanya menampilkan kutipan. Generasi jawaban OpenRouter dapat
diaktifkan secara eksplisit melalui `.env`.
