import tempfile
import unittest
from pathlib import Path

from src.dataset import load_outbreak_records


class OutbreakDatasetTests(unittest.TestCase):
    def write_csv(self, content):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        path = Path(temporary_directory.name) / "outbreaks.csv"
        path.write_text(content, encoding="utf-8")
        return path

    def test_loads_comma_delimited_records_and_quoted_commas(self):
        path = self.write_csv(
            "event_id,record_type,source,disease,country_name,date_reported,notes\n"
            'event-1,event,FAO EMPRES-i,"Influenza, avian",Exampleland,'
            '2026-12-01,"Source note, with a comma"\n'
        )

        records = load_outbreak_records(path)

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["event_id"], "event-1")
        self.assertEqual(records[0]["disease"], "Influenza, avian")
        self.assertEqual(records[0]["notes"], "Source note, with a comma")

    def test_rejects_missing_required_columns(self):
        path = self.write_csv(
            "record_id,province\n"
            "event-1,Exampleland\n"
        )

        with self.assertRaisesRegex(ValueError, "kolom dataset wabah"):
            load_outbreak_records(path)

    def test_rejects_empty_required_values(self):
        path = self.write_csv(
            "event_id,record_type,source,disease,country_name,date_reported\n"
            "event-1,event,FAO EMPRES-i,,Exampleland,2026-12-01\n"
        )

        with self.assertRaisesRegex(ValueError, "Kolom wajib kosong"):
            load_outbreak_records(path)

    def test_loads_the_provided_dataset(self):
        path = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "datasets"
            / "animal_disease_outbreaks.csv"
        )

        records = load_outbreak_records(path)

        self.assertGreater(len(records), 0)
        self.assertIn("event", {record["record_type"] for record in records})
        self.assertTrue(all(record["source_url"] for record in records))


if __name__ == "__main__":
    unittest.main()
