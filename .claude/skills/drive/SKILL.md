---
name: drive
description: Hand Claude the whole job. Takes the top plan of the board's Now queue that it can take and runs every step for it - slice, build, verify, review and ship, merge included - each step in a fresh sub-agent, phase after phase, without the owner in the chat. Stops when that plan is done, or when something needs the owner (a question only they can answer, a key, a look before it goes live). Use when the user runs /drive, says "run the queue", "do it all", "take it from here" or "drive <plan>". "/drive dry run" names the piece it would take and why, then stops.
---

# Drive

The driver of the workflow. The owner aligns once, in writing; this skill
does everything after that: slice → build → verify → review → ship, one
phase at a time, until the plan is done. It writes no code itself. Each
step runs in a fresh sub-agent with its own context, and drive keeps
only each step's result. The step skills do the work and keep their own
gates; ship merges under its own rules.

**One plan per chat.** A run drives the phases of one plan only. When
that plan has no phase left it can take, the run stops; the next plan
starts in a new chat.

**The owner's time.** Drive never stops to ask something the owner
cannot judge. A technical choice is decided and logged. Only three
things reach the owner: a product question, a step only he can do, and
a look before something goes live that the plan asks for. Each parks
the piece with one plain-language notification.

## 0. Read

1. The project's `AGENTS.md`: the `## Workflow Adapter` (board, branches
   and commits, merging, real-app checks, sensitive areas).
2. The state, as `/resume` gathers it (its step 1), without the
   briefing: `git fetch origin --prune`, the branch scan, the open PRs,
   and the newest copy of each Now plan and of the board. A park made on
   a branch may not be on the base branch yet.

## 0b. Pre-flight: check before starting, never fail halfway

The owner is in the chat now; in an hour they will not be. Everything
the run will need from them is asked here, once, before the first step.
Check, do not trust the adapter's lines:

1. **GitHub.** From this session: `git push --dry-run origin HEAD`
   works and `gh api repos/<owner>/<repo> --jq .permissions.push` is
   true. In a cloud session, a refusal that names the GitHub App or an
   organization means the app is not installed on the account that owns
   the repository.
2. **The database.** The adapter's "Test database" line, checked
   against this session: the development database's settings exist here
   (the env names are present, and the non-secret part, the URL's host
   or project id, differs from production's; keys and passwords are
   never read).
3. **A test user and a safe place to run the app**, as the adapter's
   "Real-app checks" line names them, when the plan's phases have
   something to check on screen.

When all hold, say so in one line and go on. When one fails, do not
start the steps and find out later. Tell the owner in plain words what
is missing and what it stops, then one question with the option picker:

- **Set it up now with me (recommended).** Run the `prepare` skill for
  the missing items, in this chat, then come back to step 1.
- **Use my project's real database, at my own risk.** Only for a
  missing test database. Say once what could go wrong (test rows their
  users might see, real data damaged by a mistake) and what Claude does
  to avoid it (the adapter's "Test database" rules). On a yes, write the
  dated line in the owner's words into the adapter's "Test database"
  line, commit it with the plan notes of step 2, and go on.
- **Go on without it.** Drive runs the phases that do not need the
  missing item and stops each other one before it, saying why. Without
  GitHub access nothing can be published: the run builds and verifies
  on local branches only.

An earlier "own risk" line in the adapter is the owner's standing
answer: do not ask again. Its rules still hold in every step.

## 1. Pick the piece

Walk the board's Now rows in order. With `/drive <plan>`, look at that
plan's row only. Once the run has taken a plan, every later pass looks
at that plan's row only.

For each row read the newest copy of its plan: the status line, the
phases not done with their "Blocked by" lines, the Open questions and
the Phase Log. The row's next phase is the first one not done that none
of the conditions below holds for. A phase already built on a branch
continues at the step its status line names. Skip the row when every
phase left meets one of these:

- **Parked.** The row or the status line says `⏸️ Parked`, or an Open
  questions entry marked *Parked* with no *Answered* line blocks the
  phase. A "Phase K parked" note rules out Phase K and the phases
  blocked by it, not the earlier ones.
- **Blocked.** Its "Blocked by" names a phase that is not done.
- **Waiting on the owner.** The next step is an align interview, an
  owner step, or a finished PR that waits for something of his.
- **Stuck or reverted and waiting.** The status line says `stuck after
  three fix rounds`. A row that says `reverted; next: build` is not
  skipped: the agent fixes the piece.
- **A condition this session cannot meet.** The phase needs a tool the
  session lacks (a browser, a connector). Name it.

The first row left is the piece. Say in one line per row, in order,
what was taken or skipped and why.

**Dry run** (`/drive dry run`, or "which piece would you take"): stop
here with those lines. Write nothing, commit nothing, park nothing.

No row left: go to step 5.

## 2. The branch, and a re-read

The piece's branch is the one its plan or the branch scan names, else
the branch the adapter names from an up-to-date base. Every sub-agent
works on this branch and nowhere else.

A plan can wait in the queue while other pieces merge. Before the
piece's first step in this run, check the plan's facts against the code
on the base branch: every path in Current State and in the next phase
still exists or git shows where it moved, the behaviour described is
still what the code does, and each criterion of the next phase still
fails today. A fact that changed gets a dated Phase Log line and the
same fix in Current State, committed as `docs(plans): <plan> re-read
before phase N` and pushed. A change that affects something the owner
decided is a product question: park the piece (step 3, Owner step).

## 3. Run the steps

Start at the plan's next step, then follow this order:

| Step | Who runs it | Next |
|---|---|---|
| slice | a sub-agent with the `slice` skill, when the plan has no phase list | build Phase 1 |
| build | a sub-agent with the `build` skill on phase N | verify |
| verify | a sub-agent with the `verify` skill | PASS: the review loop. FAIL: build, with the report |
| review loop | drive and sub-agents together, below | DONE: ship, or verify again if a round changed code |
| ship | a sub-agent with the `ship` skill | below |

Each step is one sub-agent, run in the foreground, because the next
step needs its result. The brief names the skill (`.claude/skills/<name>/SKILL.md`),
the plan path, the phase, the branch, and ends with this:

> Nobody is in this chat: ask no questions. Work only on branch
> `<branch>`. Push before you finish. If you park this piece, stop
> after the `park` skill's step 3. End your final message with one line
> `RESULT: <PASS | FAIL | BLOCKED | PARKED | DONE | ROUND | MERGED |
> WAITING | BACK <step> | REVERTED>`, the commit, the PR link, the
> report path if any, and any "Notification to send" line, unchanged.

A build brief after a FAIL says it is a fix round and names the report.

**The review loop.** Sub-agents cannot start sub-agents, so drive runs
the `review-loop` skill's step 1 itself: it starts the two reviewers
(standards and spec) in parallel, with the briefs that skill gives.
Then one sub-agent runs its steps 2 to 4 for that round with both
reports in its brief. Its result is ROUND when another round is due, or
DONE when the loop ends, saying whether any round changed code.

Route on the result, and check it against the repository before acting:
the commit is on the remote branch, the report says what the result
says. A sub-agent that ends without a result, or whose result does not
match the files, runs once more with the same brief. A second failure
stops the piece as stuck.

- **PARKED** from any step: the park skill already wrote the question
  and pushed. Send its notification (step 4), then step 5.
- **Owner step** found by drive itself (step 1 or 2): drive runs the
  `park` skill on the piece's branch. Then step 5.
- **BLOCKED** from verify: the verify skill closes a gap the agent can
  close itself and runs again; anything else it parks.
- **FAIL** goes back to build with the report, then the steps after
  build again in order.
- **BACK `<step>`** from ship: a gate sent the piece back. Run that
  step, then the steps after it in order.
- **Stuck.** Count every return to an earlier step on the same phase: a
  FAIL or a BACK. After the third, or a sub-agent that fails twice,
  stop the piece: a Phase Log line naming the reports, the status line
  and board row saying `stuck after three fix rounds at <step>`, pushed,
  then step 5.
- **MERGED:** ship merged and its check after the merge passed. The
  phase is done.
- **REVERTED:** what went live broke and ship put it back, or could not.
  Send its notification and stop the run: the owner sees it before the
  next merge.
- **WAITING:** the PR is finished and waits for something of the
  owner's. The piece is done for now.

## 4. Notifications

Send every "Notification to send" line a sub-agent returns with the
session's push notification tool, unchanged, one call per line. Without
such a tool, put each line first in the final message. Routine progress
sends nothing.

## 5. Next, or stop

After a MERGED piece: `git fetch origin --prune`, re-read the board, and
go back to step 1 for the same plan's next phase. Stop instead:

- when the plan has no phase left that step 1 can take;
- after a WAITING, PARKED, stuck or REVERTED piece;
- after the one piece of `/drive <plan>`.

Final message, short, in the adapter's plain language for the owner:

- each piece driven: what the user gets now, and how it ended (live,
  with how to try it; waiting on him, and for what; a question for him;
  stuck);
- anything he needs to do, most blocking first, at most three;
- what a new chat's `/drive` would take next.

Then, in a chat the owner started, run `/wrap`.

## Rules

- Drive never edits code and never skips a gate.
- Drive writes only the plan notes of step 2, the stuck lines of step
  3, the owner's "own risk" line of step 0b, and what `park` and
  `prepare` write.
- A product question is never answered here. It parks the piece and the
  run stops.
- When the owner joins the chat mid-run and asks for something, finish
  the running step, then follow `/resume`'s step 3 for his request.
- This version is started by the owner in a chat. It has no guard
  against two runs working at once, so do not put it on a schedule.
