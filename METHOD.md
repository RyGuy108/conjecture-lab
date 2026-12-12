# Method

How problems get picked and worked here. It is adapted from the public research repositories
of Cinna Davis, scaled down to one to three agents at a time. AGENTS.md has the rules that
the checks enforce; this file has the workflow around them.

## 1. Pick a target

Any size of target is welcome: a famous conjecture, a special case, an obscure variant, a
finite case, or a known result reproduced for practice. What matters is that the record says
honestly which one it is. A finite or special case is recorded as exactly that, never as the
general statement (AGENTS.md, "Scope honesty").

## 2. Check prior art, twice

Before any work, and again before a status changes, look for an earlier resolution of the
exact statement. Search under the conjecture's name, its authors' names, the objects
involved, equivalent formulations, and the source's statement number. Places to look:

- arXiv, Google Scholar, zbMATH, MathSciNet, and papers that cite the source
- OEIS, for any integer sequence involved
- erdosproblems.com, for Erdős problems
- Mathlib and `google-deepmind/formal-conjectures`, whose docstrings often record solutions
- DataCite (`https://api.datacite.org/dois?query=...`), which indexes Zenodo, figshare, and
  ResearchGate preprints that title searches miss
- GitHub, for personal Lean and proof repositories (`gh search repos "<terms>"`)

Record every search, including the ones that found nothing, in the Literature check. If the
exact statement is already settled, either stop or continue as a reproduction and say so. If a
prior resolution turns up after a claim was made, set the status to `withdrawn` with a claim
that names the earlier source.

## 3. Screen the target

Fill in the Target screen in STATEMENT.md before the first session: why this target, the best
known result and the gap it leaves, what would count (full and partial), and a first attack.
`conjecture-lab session` refuses to start until the Literature check and the screen are done.

## 4. Work in sessions

Each piece of work is one bounded session of about 30 to 60 minutes:

```sh
uv run conjecture-lab session <slug> <topic>   # problems/<slug>/sessions/<date>-<topic>.md
```

Before the first search or proof attempt, fill in the session's contract: the exact question,
its hypotheses, why it matters for the claim, the first experiment, what would falsify the
idea, and when to stop. Keep quantifiers exactly as the statement has them. Spend the last
quarter of the session checking results and writing the outcome and one next question.

Do not repeat a route that already failed unless the contract says what changed. When more
than one agent works at once, give each its own session and question, and keep the total to
one to three agents.

## 5. Keep evidence exact

Results come with the command that reproduces them, exact arithmetic or a certificate, and
pinned versions of any outside source. Data and outputs that a claim rests on are committed
with the command that regenerates them.

## 6. Claim states

| Status | Meaning |
| --- | --- |
| `open` | being worked; nothing claimed |
| `partial` | a stated special case, bound, or finite range is established |
| `proved` / `disproved` | the frozen `Claim` is settled, checked, and has a review receipt |
| `withdrawn` | an earlier claim was wrong or already resolved elsewhere; `claim` says which |

A merged pull request never changes a status by itself. `proved` and `disproved` need a review
receipt from a different reviewer on a different model, or a person (AGENTS.md).

## 7. Dependencies

Every result a proof uses is either published and cited, or proved in this repository. An
unreviewed claim, however prominent, is not used as a starting assumption.
