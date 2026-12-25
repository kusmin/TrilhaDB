PYTHON ?= python3

.PHONY: demo test lint

demo:
	$(PYTHON) -c "import sqlite3, pathlib; sqlite3.connect('examples/sample.db').executescript(pathlib.Path('examples/sample_schema.sql').read_text())"
	PYTHONPATH=src $(PYTHON) -m trilhadb.cli examples/sample.db summary
	PYTHONPATH=src $(PYTHON) -m trilhadb.cli examples/sample.db relationships
	PYTHONPATH=src $(PYTHON) -m trilhadb.cli examples/sample.db audit

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

lint:
	ruff check src tests
