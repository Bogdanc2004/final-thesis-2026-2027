.PHONY: setup run check

setup:
	python3 -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -r requirements.txt

run:
	.venv/bin/python main.py

check:
	python3 -m py_compile *.py

env:
	cp .env.example .env
