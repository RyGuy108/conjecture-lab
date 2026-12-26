# Run from the repo root. `make check` runs everything CI runs.

.PHONY: setup build controls test records proofs audit check new freeze status paper-data papers

setup: ## Python environment and Mathlib build cache
	uv sync
	lake exe cache get

build: ## Lean modules and the audit's controls, then a kernel replay of both
	lake exe cache get
	lake build
	lake build ConjectureLabControls
	LEAN_NUM_THREADS=1 lake env leanchecker $$(uv run conjecture-lab lean-modules --controls)

test: ## pytest: tooling tests and every problem's search/verify tests
	uv run pytest

records: ## status.toml, README tables, receipts, verify scripts and their controls
	uv run conjecture-lab check

proofs: ## negative tests, then every pr-tier stored SAT proof (needs cake_lpr and zstd; see README)
	uv run python negative_tests.py
	uv run conjecture-lab check-proofs --tier pr; code=$$?; \
	if [ $$code -eq 3 ]; then echo "stored proofs are not published yet: none was checked"; else exit $$code; fi

audit: build ## project-wide axiom audit, frozen statements, and the audit's own controls
	uv run conjecture-lab audit-lean
	uv run conjecture-lab audit-controls

check: test records proofs audit

new: ## make new SLUG=my_problem TITLE="..." SOURCE=arXiv:... STATEMENT="Conjecture 3.10" [LEAN=1]
	uv run conjecture-lab new $(SLUG) --title "$(TITLE)" --source "$(SOURCE)" --statement "$(STATEMENT)" $(if $(LEAN),--lean)

freeze: ## make freeze SLUG=my_problem: pin the challenge's SHA-256 in status.toml
	uv run conjecture-lab freeze $(SLUG)

paper-data: ## papers/claims.sty: the claims as LaTeX macros, for the papers
	uv run conjecture-lab paper-data

status: ## regenerate the README scoreboard and tables and docs/results.md from status.toml
	uv run conjecture-lab status --write

papers: paper-data ## papers/build/<paper>.pdf and <paper>-arxiv.zip, for every paper (needs pdflatex, bibtex, zip)
	sh papers/build.sh
