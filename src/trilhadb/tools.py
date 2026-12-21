"""Ferramentas de metadados no estilo MCP: determinísticas e somente leitura."""

from __future__ import annotations

from dataclasses import asdict

from .catalog import Catalog


def schema_summary(catalog: Catalog) -> dict:
    return catalog.summary()


def list_tables(catalog: Catalog) -> list[str]:
    return [t.name for t in catalog.tables]


def describe_table(catalog: Catalog, name: str) -> dict:
    table = catalog.table(name)
    if table is None:
        return {"error": f"tabela não catalogada: {name}"}
    return asdict(table)


def list_relationships(catalog: Catalog) -> list[dict]:
    return [asdict(r) for r in catalog.relationships]


def find_columns(catalog: Catalog, term: str) -> list[dict]:
    term = term.lower()
    return [
        {"table": t.name, "column": c.name, "type": c.type}
        for t in catalog.tables
        for c in t.columns
        if term in c.name.lower()
    ]


def audit_schema(catalog: Catalog) -> list[dict]:
    """Regras estruturais objetivas; nenhum achado lê dados de negócio."""
    findings: list[dict] = []
    indexed_first_columns: dict[str, set[str]] = {}
    for table in catalog.tables:
        if not table.primary_key:
            findings.append(
                {"rule": "table_without_primary_key", "table": table.name}
            )
        indexed_first_columns[table.name] = set()
    for rel in catalog.relationships:
        table = catalog.table(rel.from_table)
        if table is None:
            continue
        has_index = rel.from_column in table.indexed_columns
        is_pk = rel.from_column in table.primary_key
        if not has_index and not is_pk:
            findings.append(
                {
                    "rule": "foreign_key_without_index",
                    "table": rel.from_table,
                    "column": rel.from_column,
                    "references": f"{rel.to_table}.{rel.to_column}",
                }
            )
    return findings


TOOLS = {
    "schema_summary": schema_summary,
    "list_tables": list_tables,
    "describe_table": describe_table,
    "list_relationships": list_relationships,
    "find_columns": find_columns,
    "audit_schema": audit_schema,
}
