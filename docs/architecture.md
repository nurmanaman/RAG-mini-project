# Arsitektur

1. Tiga PDF regulasi resmi dan dataset wabah penyakit hewan disimpan lokal di `data/`.
2. Pypdf mengekstrak setiap halaman PDF. CSV comma-delimited dibaca sebagai
   rekaman wabah dengan metadata sumber dan tanggal.
3. Setiap halaman dan baris dataset menjadi dokumen dengan metadata sumber.
   Tokenizer multilingual MiniLM membagi teks menjadi potongan berukuran aman.
4. Sentence Transformers membuat embedding di komputer lokal. Qdrant in-memory
   menyimpan potongan selama proses aplikasi berjalan.
5. Pertanyaan dicari di Qdrant. Mode default menampilkan bukti dan sitasi tanpa
   memanggil LLM.
6. Jika `QUARANTINE_RUN_LIVE=true`, OpenRouter menerima pertanyaan dan kutipan terpilih;
   jawaban terstruktur hanya dapat mengutip ID bukti yang ditemukan.

Dataset wabah berisi jenis rekaman event, aggregate, dan case. Status berlaku
sebagaimana dicatat sumber pada waktu pelaporan, bukan jaminan keadaan terkini.
Jangan menjumlahkan kutipan hasil pencarian menjadi total atau menggunakannya
sebagai bukti jumlah tindakan karantina. Gunakan PDF kebijakan untuk pertanyaan hukum.