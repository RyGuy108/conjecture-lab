# conjecture-lab

Pipeline for digesting conjectures and building programs and Lean proofs that prove, model,
or disprove them.

Each problem goes through the same stages: check the literature, state it precisely, search
for (counter)examples, re-verify any result with independent code, prove it in Lean 4 where
possible, and have a separate agent review it before its status changes. The current focus
is math and computational problems where a counterexample would be a small finite object.
The layout is field-agnostic, so other sciences can use it too. Agents follow the rules in
[AGENTS.md](AGENTS.md).

## Setup

You need [elan](https://github.com/leanprover/elan) (the Lean toolchain manager) and
[uv](https://docs.astral.sh/uv/).

```sh
curl https://elan.lean-lang.org/elan-init.sh -sSf | sh -s -- -y --default-toolchain none
make setup   # uv sync, then lake exe cache get (downloads prebuilt Mathlib)
```

`lean-toolchain` and `lakefile.toml` pin Lean and Mathlib to the `v4.36.0` release. Always
run `lake exe cache get` before `lake build`; otherwise Lake compiles Mathlib from source,
which takes hours. Python is pinned to 3.13 in `.python-version`, and dependencies are
locked in `uv.lock`.

## Layout

```text
problems/<slug>/              one folder per problem (slug: lowercase, digits, underscores)
  STATEMENT.md                precise statement, source, literature check, plan
  RESULT.md                   status metadata plus outcome, checks, review, dead ends
  search.py                   finds (counter)examples and records them in a data file
  verify.py                   re-checks the recorded result independently; exits 0 if it holds
  test_problem.py             pytest for search.py and verify.py
ConjectureLab/Problems/*.lean optional Lean module per problem (every module is built)
templates/                    what `conjecture-lab new` copies
src/conjecture_lab/           the `conjecture-lab` CLI: new, check, audit-lean
tests/                        tests for the CLI
```

## Adding a problem

```sh
uv run conjecture-lab new my_problem --title "One-line statement" --lean
# or: make new SLUG=my_problem TITLE="One-line statement" LEAN=1
```

This creates `problems/my_problem/` from `templates/problem/`, and with `--lean` also
`ConjectureLab/Problems/MyProblem.lean`. A new problem starts as `open`. Its test is skipped
until you implement the scripts, so it does not break CI. Then:

1. Fill in STATEMENT.md, starting with the literature check.
2. Write tests, then `search.py` and `verify.py`. `verify.py` must not import other code
   from `problems/`.
3. Prove the statement in the Lean module if you can.
4. Update RESULT.md. Its first fenced `toml` block is the machine-readable record:

   | Key | Meaning |
   | --- | --- |
   | `status` | `open`, `partial`, `proved`, or `disproved` |
   | `verify` | scripts in the problem folder that re-check the claim; each must exit 0 |
   | `lean_module` | e.g. `ConjectureLab.Problems.MyProblem` |
   | `lean_theorems` | fully qualified theorems that state the claim |
   | `reviewed_by` | the separate reviewer of the latest status change |

5. Ask a separate agent to review the claim before you set `proved` or `disproved`.

## Running checks

`make check` runs everything CI runs. The individual steps:

| Command | What it checks | CI job |
| --- | --- | --- |
| `uv run pytest` | CLI tests and every problem's `test_problem.py` | python |
| `uv run conjecture-lab check` | each RESULT.md has exactly one visible metadata block; a settled claim has a check and a reviewer; `verify.py` imports no other problem code; every settled problem's verify scripts exit 0 | python |
| `lake build` | every Lean module compiles | lean |
| `lake env leanchecker ConjectureLab` | replays the compiled modules through the Lean kernel, which catches declarations added without kernel checking | lean |
| `uv run conjecture-lab audit-lean` | for each settled problem's Lean module, collects the axioms behind every declaration (private and auxiliary ones included) and allows only `propext`, `Classical.choice`, and `Quot.sound`, which catches `sorry`, custom axioms, and `native_decide`; also checks that each listed theorem is declared in that module | lean |

CI (`.github/workflows/ci.yml`) runs these on pull requests and on pushes to `main`.
[lean-action](https://github.com/leanprover/lean-action) installs the toolchain and fetches
the Mathlib cache.

## Worked example: Schur number S(2) = 4

[`problems/schur_number_two/`](problems/schur_number_two/) runs a known result through
every stage. The literature check cites Schur (1916), OEIS A045652, and Heule's S(5) = 160.
A SAT search (python-sat) finds the coloring {1, 4} ↦ 0, {2, 3} ↦ 1 and shows that n = 5
is unsatisfiable. `verify.py` re-checks that result by brute force, with no solver. The Lean
theorem `ConjectureLab.Problems.SchurNumberTwo.schurNumber_two` proves
`IsGreatest {n | ∃ c : Fin n → Fin 2, SchurFree c} 4` with kernel `decide`, using only the
standard axioms.

## Agent skills for each stage

These Claude Code skills and agents fit each stage. They are installed in the maintainer's
environment, not vendored in this repo. Each was confirmed present when this README was
written.

| Stage | Skill or agent | Use it for |
| --- | --- | --- |
| Literature check | `academic-research-skills:deep-research` | lit-review and fact-check modes: multi-source search with citations |
| | `ecc:scientific-db-openalex-database` | OpenAlex search, DOI lookup, reproducible search logs |
| | `ecc:scientific-thinking-literature-review` | search planning, screening, synthesis, citation checks |
| Planning | `superpowers:brainstorming`, `superpowers:writing-plans` | choosing an encoding and proof strategy before writing code |
| Build | `mattpocock-skills:tdd` or `superpowers:test-driven-development` | writing `test_problem.py` before `search.py` and `verify.py` |
| | `superpowers:systematic-debugging` | a search or proof that fails unexpectedly |
| Review | `independent-reviewer` agent | a fresh reviewer for a claim or a change, as AGENTS.md requires |
| | `change-gate` | verifying a finished change before a pull request |
| | `ecc:santa-method` | two independent reviewers who must both pass a high-stakes claim |
| Validation | `no-mistakes` | review, tests, push, pull request, and CI as one gated pipeline |
| | `superpowers:verification-before-completion` | running the checks before claiming a result |

No Lean-specific skill is installed. For interactive proof work, the Lean toolchain ships an
experimental MCP server, `lean-beam-mcp`, which reports goals, hover information, and
diagnostics. Register it with your agent if you need it.
