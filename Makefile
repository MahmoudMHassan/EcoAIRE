PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
.PHONY: reproduce build check verify test-science serve
reproduce:
	$(PYTHON) -m scripts.build_dataset --full
build:
	$(PYTHON) -m scripts.build_dataset
check:
	$(PYTHON) -m scripts.build_dataset --check
verify:
	$(PYTHON) -m scripts.build_dataset --full --check
serve:
	$(PYTHON) -m http.server 8077 --bind 127.0.0.1
test-science:
	$(PYTHON) -m unittest discover -s tests -v
