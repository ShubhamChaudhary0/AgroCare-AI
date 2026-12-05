.PHONY: help setup data train kb run test docker clean

PYTHON ?= .venv/bin/python
PIP ?= .venv/bin/pip

help:
	@echo "AgroCare AI"
	@echo "  make setup   Create .venv and install runtime + dev dependencies"
	@echo "  make data    Build the reproducible dataset manifest"
	@echo "  make train   Train the 39-class classifier (capped demo run)"
	@echo "  make kb      Rebuild the bilingual knowledge base"
	@echo "  make run     Start the Flask development server"
	@echo "  make test    Run the pytest suite"
	@echo "  make docker  Build the production container"
	@echo "  make clean   Remove caches, uploads and the local database"

setup:
	python3 -m venv .venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements-dev.txt

data:
	$(PYTHON) training/prepare_data.py

train:
	$(PYTHON) training/train.py --max-train-per-class 260 --max-val-per-class 50 --max-test-per-class 60 --epochs 60

kb:
	$(PYTHON) scripts/build_knowledge_base.py

run:
	$(PYTHON) run.py

test:
	TF_CPP_MIN_LOG_LEVEL=2 $(PYTHON) -m pytest -q

docker:
	docker build -t agrocare-ai .

clean:
	rm -rf .pytest_cache app/static/uploads/*.jpg instance/*.sqlite3* training/__pycache__ app/__pycache__
	find . -name '__pycache__' -type d -not -path './.venv/*' -exec rm -rf {} +
