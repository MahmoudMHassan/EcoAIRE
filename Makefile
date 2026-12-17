PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
.PHONY: reproduce build check verify test test-science test-browser serve
reproduce:
	$(PYTHON) -m scripts.build_dataset --full
build:
	$(PYTHON) -m scripts.build_dataset
check:
	$(PYTHON) -m scripts.build_dataset --check
verify:
	$(PYTHON) -m scripts.build_dataset --full --check
test: test-science test-browser
test-science:
	$(PYTHON) -m unittest discover -s tests -v
test-browser:
	node --test tests/test_application.spec.js
serve:
	$(PYTHON) -m http.server 8077 --bind 127.0.0.1

.PHONY: pilot-score
pilot-score:
	@$(PYTHON) -m experiments.pilot.score

.PHONY: check-gu
check-gu:
	$(PYTHON) -m scripts.gu_figures
