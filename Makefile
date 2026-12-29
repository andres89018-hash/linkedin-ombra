.PHONY: test lint build

test:
	PYTHONPATH=src python -m unittest discover -s tests -v

lint:
	python -m py_compile run.py src/ombra/*.py scripts/*.py tests/*.py

build:
	python run.py build-ui
