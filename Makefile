VENV := .venv
PYTHON := $(VENV)/bin/python
EXPERIMENT_DIR := distinct-element-counting-code
REPORT_DIR := distinct-elements-report

.PHONY: setup test experiments analyze replay doctor report report-final watch-report clean-report

setup:
	python3 -m venv $(VENV)
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install --editable .

test:
	$(PYTHON) -m pytest -q

experiments:
	cd $(EXPERIMENT_DIR) && ../$(PYTHON) -m experiments.run_all

analyze:
	cd $(EXPERIMENT_DIR) && ../$(PYTHON) -m experiments.analyze

replay:
	cd $(EXPERIMENT_DIR) && ../$(PYTHON) -m streams.replay

doctor:
	$(MAKE) -C $(REPORT_DIR) doctor

report:
	$(MAKE) -C $(REPORT_DIR) pdf

report-final:
	$(MAKE) -C $(REPORT_DIR) final

watch-report:
	$(MAKE) -C $(REPORT_DIR) watch

clean-report:
	$(MAKE) -C $(REPORT_DIR) clean
