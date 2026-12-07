"""Reader for the provided animal disease outbreak dataset."""

import csv
from pathlib import Path

REQUIRED_COLUMNS = {
    "event_id",
    "record_type",
    "source",
    "disease",
    "country_name",
    "date_reported",
}


def load_outbreak_records(path):
    """Load and validate comma-delimited outbreak records."""
    path = Path(path)
    if not path.is_file():
        raise ValueError(f"Dataset wabah penyakit hewan tidak ditemukan: {path}")

    records = []
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or not REQUIRED_COLUMNS.issubset(reader.fieldnames):
            raise ValueError("CSV harus memiliki kolom dataset wabah penyakit hewan.")
        for line_number, row in enumerate(reader, 2):
            if None in row:
                raise ValueError(f"Jumlah kolom tidak sesuai pada baris {line_number}.")
            record = {key: (value or "").strip() for key, value in row.items()}
            if any(not record[column] for column in REQUIRED_COLUMNS):
                raise ValueError(f"Kolom wajib kosong pada baris {line_number}.")
            records.append(record)

    if not records:
        raise ValueError("CSV dataset wabah penyakit hewan tidak berisi data.")
    return records


def outbreak_records_to_documents(records):
    """Represent each reported outbreak record as searchable evidence."""
    from langchain_core.documents import Document

    documents = []
    for record in records:
        location = ", ".join(
            value for value in (
                record.get("place_as_published", ""),
                record.get("admin2", ""),
                record.get("admin1", ""),
                record["country_name"],
            ) if value
        )
        fields = [
            ("ID rekaman", record["event_id"]),
            ("Jenis rekaman", record["record_type"]),
            ("Penyakit", record["disease"]),
            ("Kategori", record.get("category", "")),
            ("Serotipe atau strain", record.get("serotype_or_strain", "")),
            ("Lokasi yang dilaporkan", location),
            ("Tingkat lokasi", record.get("place_level", "")),
            ("Kode negara", record.get("country_iso3", "")),
            ("Spesies", record.get("species", "")),
            ("Jenis populasi", record.get("population_type", "")),
            ("Tanggal mulai", record.get("date_start", "")),
            ("Tanggal konfirmasi", record.get("date_confirmed", "")),
            ("Tanggal dilaporkan", record["date_reported"]),
            ("Jumlah wabah dalam rekaman", record.get("outbreaks", "")),
            ("Kasus dilaporkan", record.get("cases", "")),
            ("Kematian dilaporkan", record.get("deaths", "")),
            ("Status pada sumber", record.get("status", "")),
            ("Sumber", record["source"]),
            ("URL sumber", record.get("source_url", "")),
            ("Pembaruan sumber", record.get("source_updated", "")),
            ("Waktu pengambilan data", record.get("fetched_at", "")),
            ("Catatan sumber", record.get("notes", "")),
        ]
        page_content = "Laporan wabah penyakit hewan. " + "; ".join(
            f"{label}: {value}" for label, value in fields if value
        )
        documents.append(Document(
            page_content=page_content,
            metadata={
                "title": (
                    f"{record['disease']} - {record['country_name']} - "
                    f"{record['date_reported']} ({record['record_type']}; "
                    f"{record['source']}; {record['event_id']})"
                ),
                "source_url": record.get("source_url", ""),
                "source_type": "dataset",
                "record_id": record["event_id"],
                "record_type": record["record_type"],
                "disease": record["disease"],
                "country_name": record["country_name"],
                "date_reported": record["date_reported"],
            },
        ))
    return documents
