# Asisten Kebijakan Karantina

Proyek RAG lokal untuk mencari kebijakan karantina hewan, ikan, dan tumbuhan
di Indonesia. Dokumen kebijakan diproses dengan Pypdf, dipotong menggunakan
tokenizer multilingual MiniLM, lalu dicari dengan Qdrant dalam memori.

Secara default aplikasi hanya menampilkan kutipan sumber dan **tidak mengirim
pertanyaan ke layanan LLM**. Generasi jawaban melalui OpenRouter bersifat
opsional dan hanya aktif jika `QUARANTINE_RUN_LIVE=true`.

## Jalankan di Windows PowerShell

Dari folder proyek:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m ensurepip --upgrade
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m frontend.quarantine
```

Jika `.env` sudah ada, jangan menimpanya; ubah hanya variabel yang diperlukan.
Buka `http://127.0.0.1:7860` setelah indeks selesai dibuat. Hentikan aplikasi
dengan Ctrl+C di terminal yang sama.

`QUARANTINE_POLICY_PDFS` berisi path PDF relatif terhadap folder proyek,
dipisahkan dengan `|`. `QUARANTINE_DATASET_PATH` menunjuk CSV aktif. Jika
variabel tersebut tidak diisi, aplikasi memakai PDF di `data/policies/` dan
dataset default di `data/datasets/animal_disease_outbreaks.csv`.

## Sumber kebijakan resmi

- [UU Nomor 21 Tahun 2019 tentang Karantina Hewan, Ikan, dan Tumbuhan](https://jdih.karantinaindonesia.go.id/document/07868ee7-2fae-4140-9e0e-7704b295d2a2/detail)
- [PP Nomor 29 Tahun 2023 tentang peraturan pelaksanaan UU 21/2019](https://jdih.karantinaindonesia.go.id/document/2c8b704c-2b91-4dcf-89ee-9a502d5c747f/detail)
- [Peraturan Barantin Nomor 2 Tahun 2025 tentang jenis hama/penyakit karantina dan media pembawa](https://peraturan.go.id/id/perbarantin-no-2-tahun-2025)

PDF sumber disimpan di [`data/policies/`](data/policies/README.md) beserta
tautan asal dan catatan penggunaan.

## Dataset pendamping

Aplikasi memuat [`animal_disease_outbreaks.csv`](data/datasets/animal_disease_outbreaks.csv),
dataset rekaman wabah penyakit hewan yang disediakan di folder proyek. Setiap
rekaman mempertahankan jenis laporan (`event`, `aggregate`, atau `case`), tanggal,
status pada sumber, dan tautan sumbernya. Ini adalah snapshot laporan, bukan
feed real-time atau catatan tindakan karantina Indonesia. Jangan menafsirkan
hasil retrieval parsial sebagai jumlah total wabah. Detail kolom dan batasan
sumber ada di [`data/datasets/README.md`](data/datasets/README.md).

## Aktifkan generasi opsional

Isi `LLM_MODEL` dan `OPENROUTER_API_KEY` di `.env`, lalu setel
`QUARANTINE_RUN_LIVE=true`.
Dalam mode ini pertanyaan dan kutipan hasil pencarian dikirim ke OpenRouter.
Gunakan hanya pertanyaan umum dan dokumen publik. Setel kembali
`QUARANTINE_RUN_LIVE=false`
untuk pencarian lokal tanpa panggilan LLM.

## Pengujian

```powershell
python -m unittest discover -s tests -v
```