.DEFAULT_GOAL := help

# Always invoke through the interpreter (`python -m pytest`) rather than the
# bare `pytest` console script. A stray `pytest` earlier on PATH — from a uv
# tool install, a pipx shim, or another virtualenv — resolves to a different
# interpreter that does not have pytest-playwright, and the failure looks like
# "unrecognized arguments: --browser", which sends you hunting in the wrong file.
# Override if your interpreter is named something else:  make test PYTHON=python
PYTHON ?= python3
.PHONY: help install install-python install-node test test-python test-node smoke api ui perf serve report clean learn learn-lab learn-solutions

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

install: install-python install-node ## Install both stacks

install-python: ## Install the pytest-playwright stack
	$(PYTHON) -m pip install -r python/requirements.txt
	$(PYTHON) -m playwright install --with-deps chromium

install-node: ## Install the Playwright Test stack
	cd node && npm ci && npx playwright install --with-deps chromium

test: test-python test-node ## Run everything

test-python: ## Run the pytest-playwright suite in parallel
	cd python && $(PYTHON) -m pytest -n auto

test-node: ## Run the Playwright Test suite
	cd node && npx playwright test

learn: ## Show your lab progress (these FAIL until you write them - that's the point)
	@cd python && $(PYTHON) -m pytest learn --ignore=learn/solutions -q --no-header -rN || true
	@echo ""
	@echo "Failures above are your worklist. Start with docs/labs/01-api.md"

learn-lab: ## Run one lab, e.g. make learn-lab LAB=01 ARGS="-k login"
	cd python && $(PYTHON) -m pytest learn/test_lab$(LAB)*.py $(ARGS)

learn-solutions: ## Run the worked solutions (needs the gitignored solutions/ folder)
	@test -d python/learn/solutions || { \
	  echo "python/learn/solutions/ is not here — it is kept out of the repo."; \
	  echo "Copy it in from your lab-solutions folder, then re-run."; exit 1; }
	cd python && $(PYTHON) -m pytest learn/solutions -q

smoke: ## Run only the smoke tests in both stacks
	cd python && $(PYTHON) -m pytest -m smoke
	cd node && npx playwright test --grep @smoke

api: ## API-layer tests only (no browser, seconds not minutes)
	cd python && $(PYTHON) -m pytest -m api
	cd node && npx playwright test --project=api

ui: ## Browser tests only
	cd python && $(PYTHON) -m pytest -m ui
	cd node && npx playwright test --project=chromium

perf: ## Run the k6 load profile against a locally started app
	$(PYTHON) app/server.py --port 8000 --db db/perf.db --reset & \
	sleep 2; k6 run perf/todos-load.js; kill %1

serve: ## Run the app on :8000 for manual exploration
	$(PYTHON) app/server.py --port 8000 --db db/dev.db --reset

report: ## Open the last Playwright HTML report
	cd node && npx playwright show-report

clean: ## Remove generated artifacts and databases
	rm -rf python/artifacts python/results python/.pytest_cache \
	       node/playwright-report node/test-results node/results \
	       perf/summary.json db/*.db
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
