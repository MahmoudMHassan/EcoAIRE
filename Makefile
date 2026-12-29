PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
.PHONY: passages download-sources reproduce build check verify test test-science test-browser serve
download-sources:
	$(PYTHON) -m scripts.download_sources
reproduce:
	$(PYTHON) -m scripts.build_dataset --full
build:
	$(PYTHON) -m scripts.build_dataset
passages:
	$(PYTHON) -m scripts.source_highlights --write
check:
	$(PYTHON) -m scripts.source_highlights
	$(PYTHON) -m scripts.build_dataset --check
	$(PYTHON) -m experiments.staged.score --check
	$(PYTHON) -m experiments.staged.studio_report --check
	$(PYTHON) -m experiments.staged.studio_report --pinned --check
	$(PYTHON) -m experiments.staged.hybrid_report --check
	$(PYTHON) -m experiments.staged.validation_report --check
verify:
	$(PYTHON) -m scripts.source_highlights
	$(PYTHON) -m scripts.build_dataset --full --check
	$(PYTHON) -m experiments.staged.run --verify experiments/staged/run.json
	$(PYTHON) -m experiments.staged.score --check
	$(PYTHON) -m experiments.staged.studio_report --verify
	$(PYTHON) -m experiments.staged.studio_report --pinned --verify
	$(PYTHON) -m experiments.staged.hybrid_report --verify
	$(PYTHON) -m experiments.staged.validation_report --verify
	ECOAIRE_VERIFY_SOURCES=1 $(PYTHON) -m unittest discover -s tests -p test_studio.py -v
test: test-science test-browser
test-science:
	$(PYTHON) -m unittest discover -s tests -v
test-browser:
	node --test tests/test_application.spec.js
serve:
	$(PYTHON) -m http.server 8077 --bind 127.0.0.1

.PHONY: pilot-score staged-score
pilot-score:
	@$(PYTHON) -m experiments.pilot.score
staged-score:
	@$(PYTHON) -m experiments.staged.score

.PHONY: check-gu
check-gu:
	$(PYTHON) -m scripts.gu_figures
