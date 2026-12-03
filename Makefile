# Run from the repo root. `make check` runs everything CI runs.

.PHONY: setup build test records audit check new

setup: ## Python environment and Mathlib build cache
	uv sync
	lake exe cache get

build: ## Lean modules; fetching the cache first keeps Mathlib from compiling from source
	lake exe cache get
	lake build
	LEAN_NUM_THREADS=1 lake env leanchecker ConjectureLab

test: ## pytest: tooling tests and every problem's search/verify tests
	uv run pytest

records: ## problem records, sorry/axiom scan, verify scripts of settled problems
	uv run conjecture-lab check

audit: build ## settled claims' Lean theorems use only the standard axioms
	uv run conjecture-lab audit-lean

check: test records audit

new: ## make new SLUG=my_problem TITLE="..." [LEAN=1]
	uv run conjecture-lab new $(SLUG) --title "$(TITLE)" $(if $(LEAN),--lean)
