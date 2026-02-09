MAIN			= main.py
PYTHON			= python3
PIP				= $(PYTHON) -m pip

MYPY_FLAGS		= --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
DEPENDENCIES	= pytest flake8 mypy
FLAKE			= $(PYTHON) -m flake8
MYPY			= $(PYTHON) -m mypy

all: run

run: install
	$(PYTHON) $(MAIN) maps/easy/02_simple_fork.txt

install:
	$(PIP) install $(DEPENDENCIES)


debug: install
	$(PYTHON) -m pdb $(MAIN)

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache
	rm -rf output.txt

lint: install
	$(FLAKE) .
	$(MYPY) $(MYPY_FLAGS) .

lint-strict: install
	$(FLAKE) .
	$(MYPY) $(MYPY_FLAGS) --strict .

.PHONY: install run debug clean lint lint-strict