"""CLI de demonstração: python -m trilhadb.cli <banco.db> <comando> [arg]"""

from __future__ import annotations

import json
import sys

from .catalog import extract_sqlite
from .tools import TOOLS


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    aliases = {
        "summary": "schema_summary",
        "relationships": "list_relationships",
        "audit": "audit_schema",
        "describe": "describe_table",
    }
    command = aliases.get(argv[1], argv[1]) if len(argv) > 1 else ""
    if len(argv) < 2 or command not in TOOLS:
        print(__doc__)
        print("comandos:", ", ".join(sorted(TOOLS)))
        return 2
    catalog = extract_sqlite(argv[0])
    tool = TOOLS[command]
    result = tool(catalog, argv[2]) if len(argv) > 2 else tool(catalog)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
