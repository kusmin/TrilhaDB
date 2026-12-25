import pathlib
import sqlite3
import tempfile
import unittest

from trilhadb.catalog import extract_sqlite
from trilhadb.redaction import redact
from trilhadb.tools import (
    audit_schema,
    describe_table,
    find_columns,
    list_relationships,
)

SCHEMA = pathlib.Path(__file__).parents[1] / "examples" / "sample_schema.sql"


class CatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        db = pathlib.Path(cls.tmp.name) / "sample.db"
        sqlite3.connect(db).executescript(SCHEMA.read_text())
        cls.catalog = extract_sqlite(db)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_summary_counts_sample_schema(self):
        summary = self.catalog.summary()
        self.assertEqual(summary["tables"], 5)
        self.assertEqual(summary["views"], 1)
        self.assertEqual(summary["relationships"], 3)

    def test_describe_table_shows_columns_and_pk(self):
        pedidos = describe_table(self.catalog, "pedidos")
        names = [c["name"] for c in pedidos["columns"]]
        self.assertIn("cliente_id", names)
        self.assertTrue(
            next(c for c in pedidos["columns"] if c["name"] == "id")["primary_key"]
        )

    def test_relationships_form_the_trail(self):
        pairs = {(r["from_table"], r["to_table"]) for r in list_relationships(self.catalog)}
        self.assertIn(("pedidos", "clientes"), pairs)
        self.assertIn(("pedido_itens", "produtos"), pairs)

    def test_find_columns_by_term(self):
        hits = find_columns(self.catalog, "email")
        self.assertEqual(hits, [{"table": "clientes", "column": "email", "type": "TEXT"}])

    def test_audit_flags_table_without_primary_key(self):
        findings = audit_schema(self.catalog)
        self.assertIn(
            {"rule": "table_without_primary_key", "table": "eventos_sem_chave"},
            findings,
        )

    def test_unknown_table_is_an_error_not_a_guess(self):
        self.assertIn("error", describe_table(self.catalog, "nao_existe"))


class RedactionTest(unittest.TestCase):
    def test_masks_connection_string_password(self):
        text = "connecting to postgres://app:s3cr3t@db.internal:5432/shop"
        self.assertNotIn("s3cr3t", redact(text))

    def test_masks_key_value_and_bearer(self):
        self.assertNotIn("abc123", redact("api_key=abc123"))
        self.assertNotIn("tok.en", redact("Authorization: Bearer tok.en"))


if __name__ == "__main__":
    unittest.main()
