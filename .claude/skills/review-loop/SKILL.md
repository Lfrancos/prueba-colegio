---
name: review-loop
description: Review a built phase's diff on two axes (the project's standards, and the plan it implements), triage every finding into the project's triage log, fix only Must-fix and Should-fix items test first, and repeat at most three rounds. Use when the user runs /review-loop, after verify passes, or when a plan's next step says "review".
---

# Review loop

The fifth step of the workflow: align → slice → build → verify →
**review** → ship. The goal is to stop review loops, not to start them:
every finding is decided once, written down, and never argued again.

## 0. Read

1. `AGENTS.md`: the adapter's review triage log, the sensitive areas, the
   critical rules.
2. The plan: decisions, "decides alone / stops", the phase's criteria and
   test seams.
3. The triage log: what earlier rounds already decided on this branch.
4. The fixed point: the merge base with the base branch (`git merge-base
   HEAD <base>`). The diff is `git diff <merge-base>...HEAD`; check it is
   not empty.

## 1. Review, two axes, kept apart

Run two reviewers with fresh context, in parallel (sub-agents), each given
the diff command, the commit list and only its own sources:

- **Standards.** `AGENTS.md`, the living doc of the area, and the
  decision log (so a deliberate inconsistency is not reported as drift).
  Brief: every place the diff breaks a written rule, citing the file and
  the rule; bugs the diff introduces (a concrete input and the wrong
  result); and the fixed question **"do the living docs and `AGENTS.md`
  still describe the code after this diff?"** Judgement calls labelled as
  such.
- **Spec.** The plan. Brief: criteria missing or partial; behaviour the
  plan did not ask for; anything that decides what the plan left to the
  owner; criteria that look implemented but wrong. Quote the plan line.

Where the session has a built-in `code-review` skill, the Standards
reviewer may use it at high effort with the same sources. Do not merge or
rerank the two reports.

## 2. Triage every finding

For each finding, read the real code (cite `file:line`) and decide:

- **Must-fix:** a bug, a security or data issue, a broken criterion or
  written rule.
- **Should-fix:** real and cheap to fix now, or a doc made false by the
  diff.
- **Acceptable-as-is:** real, but the cost or risk of fixing outweighs it
  here; say why in a sentence and where it is tracked if it should come
  back.
- **Ignore:** not true for this code, or already settled (name where).

Anything that needs the owner (a stop in the plan or the standing list,
a product decision) is not fixed. Log it as Declined with "parked", finish
the round's other fixes, then park the piece with the `park` skill.

Append to the triage log in its existing shape: a heading for the branch,
date and round, then the Implemented, Declined and Repeated tables. Every
finding lands in exactly one table.

## 3. Fix, test first

For each Must-fix and Should-fix: a failing test at a seam the plan lists
(or the finding's own seam, added to the plan with a reason), then the
smallest change that passes it. No refactors beyond the finding. One
commit per round (`fix(<area>): review round N`), the triage log updated
with the commit.

Then the full test suite, lint on touched files, and the adapter's docs
check. If code changed, the verify report is stale: mark it so in the
Phase Log, and verify runs again before ship.

## 4. Loop or stop

Run another round, on the new commit's diff only, when this round changed
behaviour (a Must-fix, or a Should-fix that touched code paths). Stop when
a round finds no Must-fix and its fixes were docs or refactors with no
behaviour change, and say so in the log. Stop after round three whatever
is left, and report it.

Final message, short: rounds run, findings per class, commits, anything
parked, and the next step (verify again if code changed, else ship). Add
a Phase Log line saying the same.
