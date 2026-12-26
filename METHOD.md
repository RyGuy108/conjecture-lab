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
involved, equivalent formulations, and the source's statement number. The places to look, and what
counts as having read them, are in **docs/prior-art-venues.md**, the one list for this section and section 10.
When earlier work turns up somewhere that is not on it, add the place there.

A claim that something is new needs more than these searches: section 10.

Record every search, including the ones that found nothing, in the Literature check. If the
exact statement is already settled, either stop or continue as a reproduction and say so. If a
prior resolution turns up after a claim was made, set the status to `withdrawn` with a claim
that names the earlier source.

**Other AI projects.** `conjecture-lab new` also searches the public repositories in `prior-repos.toml` for the source. If one names it,
read those files first; the folder is made once `--prior-read` says what they show. `conjecture-lab prior <slug>` repeats the search, before
a status changes and again before anything leaves the repository. A match is a place to read, never a result to build on, and no match does not show that nobody was there.

**Closed targets.** A target that earlier work has settled goes into `excluded.toml`, with the source of the
problem, its statement number and the earlier work, whether or not work on it had started here. `conjecture-lab new`
asks for the source and the statement number of each new target. It compares them with that list and with
every folder, on main, in the checkout and on unmerged branches. A target from the same source as an earlier folder needs a reason why it is another one, and a closed
target is only taken up on purpose, as a reproduction.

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

**Review comes before new problems.** A folder waits for a review when it has a written proof (PROOF.md) or a novelty record,
and no person or different model has reviewed it. While more than 10 folders wait, `conjecture-lab new` makes no new one
(Ryan's yes, 2026-12-25). Easy and obscure targets are as welcome as before; the limit only sets the order. Work in
existing folders is not limited. Lowering a claim's novelty level does not take a folder off the list. A review does: the reviewer writes the Review section of RESULT.md,
naming the commit, and sets `reviewed_commit` in `status.toml`. When a folder gets a new proof or a stronger claim later,
take `reviewed_commit` out again. The check refuses a `reviewed_commit` that is not a commit before HEAD, and one whose PROOF.md has
changed since: then a reviewer reads the change and names the new commit. A folder set back to `open` stays on the list.

A merged pull request never changes a status by itself. `proved` and `disproved` need a review
receipt from a different reviewer on a different model, or a person (AGENTS.md).

## 7. Review before promotion

A review is an adversarial audit of one exact commit by someone who did not do the work, on
a different model, or a person. `conjecture-lab review-prep <slug>` prints the commit, the
claim, this checklist, and a receipt with every field filled in except the reviewer's own:

1. Check out exactly that commit and re-run every check (`make check`).
2. Compare STATEMENT.md and the challenge: same quantifiers, domains and edge cases.
3. Reconstruct the argument or computation from RESULT.md instead of trusting its prose.
4. Write at least one near-miss input of your own and confirm the verify script rejects it.
5. For a written proof, recompute the lemmas and the displayed formulas from the definitions (below), and list in
   the Review section, by number, which ones you recomputed and which you only read.
6. Search for prior art again under the exact statement.
7. Write the Review section of RESULT.md and commit the receipt, or for a `partial` problem set `reviewed_commit`.

**Test a proof against its definitions.** A program that evaluates a formula as it is printed agrees with the
printed formula, also when a factor was lost on the way to it. So every PROOF.md has a `check_lemmas.py` that takes small cases,
computes the objects of each lemma directly from the definitions in STATEMENT.md, and compares both sides of each displayed
equality or inequality with them. It never takes a value from the proof's own formulas. `problems/house_saturation/check_lemmas.py`
is the model. A lemma that no small case reaches is listed in PROOF.md as not checked by program. `lemma_check` in `status.toml`
names the script, and CI runs it (from `verify` or from test_problem.py). `lemma_check = "pending"` says that it is still to be written; such a
proof cannot count as reviewed.

## 8. More than one account

When more than one account works here, COLLAB.md coordinates them. Claim a problem with
`conjecture-lab claim <slug> --account <name>` on your own branch before working on it, and
run `conjecture-lab claims` to see the board and any overlapping work on other branches.

## 9. Dependencies

Every result a proof uses is either published and cited, or proved in this repository. An
unreviewed claim, however prominent, is not used as a starting assumption.

## 10. The novelty gate

Four results first recorded here as new were not: an orthogonal array beaten by doubling a
published one, a point set beaten by deleting points from a public record, a Turán bound that
is a 2007 lemma on doubled Steiner systems plus point deletion, and circuits already in a
public repository. Each time the searches of section 2 had been done and recorded. This gate
is what a claim of novelty needs on top of them.

**Claim file.** Each problem states what it establishes in `problems/<slug>/claims.toml`, one
entry per claim: the quantity, its parameters, whether the claim is an upper bound, a lower
bound, an exact value or something else, the value, whether the inequality is strict, the
previous best with the source it was read in, how the claim is checked (`ci`, `ci-scheduled`,
`off-ci`, `unchecked` and so on), and its novelty level. Where a script checks the claim,
`conjecture-lab check` fails if the value differs from the recorded one, if the script does not
print the claim, or if it accepts a copy of the record with a better value. README.md gives the
format.

**Levels.** Every claim has one of three:

| Level | Meaning | May be called new, first or exact in a paper, an abstract or a claim? |
| --- | --- | --- |
| `none` | a reproduction, a check of a published result, a negative result, or a claim whose novelty record has a source that nobody read | no |
| `candidate` | the author's novelty record is complete: every source that applies was read, in full or in part | no |
| `new-reviewed` | a person or a non-Claude model redid the record blind and agreed | yes |

**Novelty record.** `problems/<slug>/novelty.toml` holds, for each claim above `none`, who
searched, when, and for every source below the exact query and what it found. A source that
cannot apply is recorded as not applicable, with the reason; it is never left out.

The sources are the headings of docs/prior-art-venues.md. Each entry also says how much was read:

- `read = "full"`: every result of the query, or the whole table or page named;
- `read = "partly"`, with `gap`: what was left out;
- `read = "no"`: the site refused, asked for a human check, or was not opened.

A source that nobody read is not a source where nothing was found. A claim with one is `none`, however long the record.
Only Google Scholar has a stand-in: a list of citing works from another index, under `forward-citations`.

The previous best is read in its original source, not in a summary and not in this repository, and
`previous_best_quote` in the record holds the line or table cell that gives it, copied from there.

**One-step constructions.** The same file records, for each claim, an attempt to reach or
beat the value in one step from known results: doubling; products and blow-ups; direct sums;
the standard recursive constructions for the object; restriction, deletion and monotonicity
from a larger known object; published tables; and a one-line corollary of a cited theorem.
Each is tried by computer when that is cheap. An entry says what was tried and what it gave, or
why the construction does not apply, and whether it reaches the value. If any of them does, the
claim is not new.

**Independent review.** A claim becomes `new-reviewed` when a person, or an account that did
not do the work and runs on a model that is not a Claude model, redoes both parts from scratch.
One Claude model checking another (Fable checking Opus, say) counts as a different model for
correctness (section 7), but not here: they are trained alike and miss the same sources (Ryan's
rule, 2026-12-23).

1. Before opening the author's `novelty.toml` or the Literature check, write your own record
   for the claim (same format) from the statement alone and commit it.
2. Only then read the author's record and compare. Write down what each side found that the
   other missed and how each difference was settled.
3. If your record or the comparison turns up prior art or a construction that reaches the
   value, the verdict is not new: the level goes to `none` and RESULT.md says why.
4. Otherwise write the receipt `reviews/<slug>/novelty-<claim id>.toml` (format in README.md).

The model name alone is not enough: a receipt without the reviewer's own committed record is
refused, whoever wrote it. The check cannot tell
whether the reviewer looked at the author's record first, so step 1 is on their word. A receipt
covers one claim as written. Any change to the claim's entry other than its level voids it.

**Freshness.** Searches age. Before a paper is submitted or a record is deposited anywhere,
every claim in it has its novelty search rerun within the seven days before:
`conjecture-lab novelty-fresh <slug>` lists the claims whose newest record is older.

## 11. Before anything leaves the repository

Nothing is submitted, deposited, posted or sent without Ryan's yes (COLLAB.md). Before asking
for it, the account preparing the submission goes through this list and records the outcome
in the pull request:

1. `conjecture-lab novelty-fresh` passes for every problem the paper uses, and `conjecture-lab prior` was run for each on the day.
2. Every result the paper calls new, first or exact is `new-reviewed` in its claim file. The paper names each `gap`
   in the novelty records of its claims, and each result that no different model or person has reviewed.
3. Every number, table and bound in the paper equals the one in the claim files and run logs,
   and is generated from them wherever a generator exists. A number typed by hand that depends on a claim has the
   comment `% claim: <problem>/<claim id> = <value>` on its line, so that the check fails when the claim moves on. The build is from a clean checkout of
   a commit on main with CI green.
4. Every "proved", "verified" and "checked" says how: in CI, off-CI by a named checker, or not
   yet. An upper bound whose proof is not checked in CI is described as such.
5. Every file the paper calls ancillary exists in the deposit, at the path the paper gives.
6. Each previous best and each citation was opened in its original source by the account
   preparing the submission, and the statement number matches.
7. One person who knows the area, where possible the holder of the previous record, has been
   sent the result and the claim, and has had a week to reply. Ryan sends this; agents only
   draft it.
