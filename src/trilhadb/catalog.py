"""Catálogo normalizado de metadados e extrator SQLite (somente leitura)."""

from __future__ import annotations

import sqlite3
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Column:
    name: str
    type: str
    not_null: bool
    primary_key: bool


@dataclass
class Relationship:
    from_table: str
    from_column: str
    to_table: str
    to_column: str


@dataclass
class Table:
    name: str
    columns: list[Column] = field(default_factory=list)
    indexes: list[str] = field(default_factory=list)
    indexed_columns: list[str] = field(default_factory=list)

    @property
    def primary_key(self) -> list[str]:
        return [c.name for c in self.columns if c.primary_key]


@dataclass
class Catalog:
    tables: list[Table] = field(default_factory=list)
    views: list[str] = field(default_factory=list)
    triggers: list[str] = field(default_factory=list)
    relationships: list[Relationship] = field(default_factory=list)

    def table(self, name: str) -> Table | None:
        return next((t for t in self.tables if t.name == name), None)

    def summary(self) -> dict:
        return {
            "tables": len(self.tables),
            "views": len(self.views),
            "triggers": len(self.triggers),
            "indexes": sum(len(t.indexes) for t in self.tables),
            "relationships": len(self.relationships),
        }

    def to_dict(self) -> dict:
        return asdict(self)


def extract_sqlite(path: str | Path) -> Catalog:
    """Lê apenas metadados de um arquivo SQLite, sem tocar em linhas de dados."""
    uri = f"file:{Path(path).resolve()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        catalog = Catalog()
        objects = conn.execute(
            "SELECT type, name FROM sqlite_master "
            "WHERE name NOT LIKE 'sqlite_%' ORDER BY type, name"
        ).fetchall()
        for kind, name in objects:
            if kind == "view":
                catalog.views.append(name)
            elif kind == "trigger":
                catalog.triggers.append(name)
            elif kind == "table":
                table = Table(name=name)
                for _cid, col, ctype, not_null, _default, pk in conn.execute(  # nosemgrep: seguranca.semgrep.selatora.py-sql-formatado -- PRAGMA com nome de tabela do catálogo SQLite local
                    f'PRAGMA table_info("{name}")'
                ):
                    table.columns.append(
                        Column(col, ctype or "", bool(not_null), bool(pk))
                    )
                for row in conn.execute(f'PRAGMA index_list("{name}")'):  # nosemgrep: seguranca.semgrep.selatora.py-sql-formatado -- PRAGMA com nome de tabela do catálogo SQLite local
                    table.indexes.append(row[1])
                    for info in conn.execute(f'PRAGMA index_info("{row[1]}")'):  # nosemgrep: seguranca.semgrep.selatora.py-sql-formatado -- PRAGMA com nome de tabela do catálogo SQLite local
                        if info[2] not in table.indexed_columns:
                            table.indexed_columns.append(info[2])
                catalog.tables.append(table)
                for fk in conn.execute(f'PRAGMA foreign_key_list("{name}")'):  # nosemgrep: seguranca.semgrep.selatora.py-sql-formatado -- PRAGMA com nome de tabela do catálogo SQLite local
                    # id, seq, table, from, to, on_update, on_delete, match
                    catalog.relationships.append(
                        Relationship(name, fk[3], fk[2], fk[4] or "id")
                    )
        return catalog
    finally:
        conn.close()
