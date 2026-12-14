---
name: resume
description: Start-of-session briefing. Reads the project's board, plans, branches and open PRs, tells the owner where things stand and what to do next, and asks one question - continue, pick another plan, or bring in something new or urgent. New work goes through align when it needs a plan, and the board is reordered so nothing is lost. Use when the user runs /resume, opens a session with "where are we", "what's next", "what should we work on", or brings new work that may change priorities.
---

# Resume

The entry point of every session. The owner should never have to remember
where things were. Everything comes from the repository, not from memory of
earlier chats.

## 1. Read, without asking

Read the project's `AGENTS.md` and its `## Workflow Adapter` section: where
the board and plans live, the base branch, the merge rule, the language.
If there is no adapter, say the project needs `/flow:setup` and stop.
Then gather:

- **Git:** current branch, uncommitted changes (`git status --short`),
  commits ahead of or behind the base branch.
- **Branches in flight:** fetch every remote branch (`git fetch origin
  --prune`), then run the branch scan from the repository root:
  `node "${CLAUDE_SKILL_DIR}/scripts/branches-in-flight.mjs" --base <base branch> --plans <plans folder>`.
  It lists each branch that still holds work the base branch lacks, with
  the plan files it changes; squash-merged branches drop out. It ends with
  branches still on the remote that the base already has, in two lists:
  every commit already in the base (with a delete command), and changes
  the base holds without the commits (squash merges, or work made and
  undone on the branch). For the briefing, build one delete command from
  the first list plus each branch of the second whose PR merged (check it
  on GitHub), leaving out any branch with an open PR. Give it to the owner
  with the count; only the owner runs it, never the agent. If the scan
  exits with an error, say so in the briefing; never read a failed scan as
  "nothing in flight". A repository with no remote has no branches in
  flight to scan: list the local branches instead and say so.
  Work happens on branches and new chats start from the base, so the
  base's copy of a plan can be stale: for each plan a branch changes, read
  the branch's copy (`git show origin/<branch>:<path>`) and brief from the
  newest one, the copy whose last commit touching that file is the most
  recent (`git log -1 --format=%cI origin/<branch> -- <path>`, the same
  for the base).
- **Open PRs:** the open PRs (`gh pr list --state open`, or the session's
  GitHub tools) with each PR's title, branch, CI state and whether it
  waits on the owner. Match them to the branches in flight: a branch with
  no PR is work nobody can see on GitHub, and the briefing says so. Before
  calling a branch "no PR", look for a closed one on it (`gh pr list
  --state closed --head <branch>`); the list also holds merged PRs, so
  check which it is. A PR closed without merging is "PR closed", which
  usually means the branch is stale.
- **Parked questions:** every plan whose status line or board row says
  `⏸️ Parked` or that it waits on the owner, and every Open questions
  entry marked "*Parked, waiting on*" with no "*Answered*" line under it.
  Look in the newest copy of each plan and of the board, a branch's
  included: the `park` skill commits on the piece's branch, so the base
  may not show it yet. Take the question, the recommendation and what
  each answer leads to from the entry.
- **The board:** the Now queue in order, with each plan's state and next
  step; the first few under Next; the "To try" list; the count of loose
  ends.
- **Plans in progress:** for each Now plan, its status line, its first phase
  not yet done, the last Phase Log entry, any Open questions, and any owner
  checks not yet confirmed. Use the newest copy of the plan (above).
- **Evidence:** the latest verify report for the piece on the current
  branch, in the adapter's evidence folder.

If the board and reality disagree (a plan says in review but its PR is
merged, a branch with no plan), note it for the briefing. Do not fix it
silently.

## 2. Brief

One message, short, in this order:

1. **Parked questions:** first, when there are any. One line each: the
   plan, the question, the recommendation. The owner can answer here; the
   answer is written as the `park` skill's step 5 says and the plan goes
   back to its place in the queue.
2. **Where we are:** branch, uncommitted work, the branches in flight
   (branch, plan, next step, its PR or "no PR"), PRs waiting and what each
   needs from the owner. Merge order if they are stacked.
3. **Plans:** a table of the Now queue, in order, with state and next
   step. One line for Next ("N plans waiting: ..."), one for the "To try"
   list, and one for loose ends.
4. **Mismatches:** only if any.
4b. **Not ready for Claude to work alone:** only if a `### Ready for
   /drive` line in the adapter says missing, or a check failed while
   gathering (a fetch or push refused, no access to the repository from
   this session). One line each, in plain words, and that `/prepare`
   sets it up with them step by step.
5. **Recommendation:** one item and why. Prefer, in this order: what blocks
   other work or waits on the owner (a PR to merge, a question to answer);
   a piece already on a branch, at its next step; the top of the Now queue
   that is not waiting on the owner. Name the exact next step and the
   branch it continues on.

Then one question, with the option picker if available:

- **Continue with the recommendation** (first, marked recommended).
- **Work on another plan** (the owner names it).
- **Something new or urgent** (the owner describes it).

If the owner already said what they want in the same message, skip the
question and act on it.

## 3. Act on the answer

**Continue or another plan.** Start that plan's next step through the flow
skill for that step (`align`, `slice`, `build`, `verify`, `review-loop`,
`ship`), or hand the whole plan to `drive` when the owner wants Claude
to carry it to the end. State which step and phase you are starting. When the piece
already has a branch, continue on it; never start the step again from the
base.

**The owner says "merge" (in any words) about a PR that is waiting.**
Run the `ship` skill on it from its gate check. Claude merges when the
gates pass and nothing of the owner's is still open; if something is,
say what in plain words.

**The owner says "do it all" or "take it from here".** Run the `drive`
skill.

**The owner says he tried a "To try" entry.** Remove the entry from the
board and add a dated "checked by <owner>" line, with what he reported,
to that plan's Phase Log. If he saw something wrong, that is new work:
treat it as below.

**Something new or urgent.** Decide its size, then say in one line which
path you chose:

- **Needs a plan:** anything with a decision only the owner can make,
  user-visible behaviour, more than one session, or a sensitive area. Run the
  `align` skill on it. After the plan is written, go to *Reorganize*.
- **Small, no plan:** a bug with an obvious fix, a typo, one session of
  mechanical work. Add it to the board's loose ends with today's date,
  then do it, following the adapter's rules.
- **A change to an existing plan:** open that plan, record the change as a
  dated decision in it, and adjust its phases. Ask only what the plan does
  not already answer.

**Reorganize.** When new work jumps the queue, the board must say so:

1. Ask one question: where it goes. Usually "Now, before the rest" or
   "Next". Recommend based on what the owner said about urgency.
2. Update the board: add or move the row, and keep Now ordered with the
   urgent item first.
3. For each plan it displaces mid-phase, add a dated Phase Log line ("Paused
   for <new item>; resume at phase N") and set its status line to say it is
   paused. Never delete or rewrite a plan's history.
4. If uncommitted work belongs to a paused plan, commit it on that plan's
   branch before switching. Never discard it.

## Rules

- One question at a time. The briefing ends with exactly one.
- Never build before the owner has picked a path.
- The board is the source of truth. The briefing reports it; the
  reorganize step and a tried "To try" entry are the only places this
  skill writes it.
- Keep the briefing short enough to read in thirty seconds.
