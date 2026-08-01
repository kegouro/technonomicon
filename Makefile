.PHONY: install test lint typecheck check compile demo validate brand clean

install:
	python -m pip install -e '.[dev]'

test:
	python -m pytest

lint:
	python -m ruff check src tests scripts

typecheck:
	python -m mypy src/pharos_technikon

check: lint typecheck test

compile:
	technikon compile

demo:
	bash examples/run_demo.sh

validate:
	python scripts/validate_release.py

brand:
	python scripts/validate_brand.py

clean:
	rm -rf .technikon .ppm .pytest_cache .ruff_cache .mypy_cache dist build
