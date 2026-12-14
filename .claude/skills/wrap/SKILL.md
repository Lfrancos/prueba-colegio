---
name: wrap
description: End-of-chat close-out. Writes the session into the active plan's Phase Log, updates its status line and board row, runs the docs check, commits and pushes, says plainly what is left on a branch without a PR, lists at most three things waiting on the owner, and ends with "Next: open a new chat and type /resume" and the branch and PR the work is on. Use when the user runs /wrap, says "wrap up", "we're done", or when the chat's one step is finished.
---

# Wrap

The last thing in every chat. A chat does one step (align, slice, build a
phase, verify it, review it, or ship it), then wraps. The next chat starts
with `/resume` and reads only what this step wrote into the
repository.

## 1. Write it down

Read the project's `AGENTS.md` `## Workflow Adapter` for the board path,
the base branch and the docs check. Find the plan this chat worked on (the
branch, the files touched, or what the owner named). Then:

- Add one dated entry at the bottom of the plan's Phase Log: what was done,
  what was learned, any owner step, and the branch and PR. Append only;
  never edit an earlier entry.
- Update the plan's `> **Plan status:**` line and its row on the board so
  both name the same next step. A plan parked on the owner keeps its
  `⏸️ Parked` mark and its question: wrap adds the history and never
  clears a park, unless the owner answered in this chat.

If no plan fits, add a dated line to the board's Loose ends section instead.

## 2. Save it

1. Run the adapter's docs check. Fix what it reports in files this chat
   touched. If a failure is older than this chat, say so and leave it.
2. If the current branch is the base branch, make a `docs/<slug>` branch
   first; never commit to the base. Stage only the plan, the board and
   the files this chat changed, commit in the adapter's commit style, and
   push. Pushing here covers branches that `align` and `slice` leave
   local by design.
3. Run `git status` and compare every local branch this chat touched with
   its remote and its PR. A pushed branch with work and no PR gets a draft
   PR now (the `build` skill's title and body; for a branch that holds
   only a plan, `docs(plans): <plan>`), so no work sits where only a
   branch list would find it. Say plainly, one line each: "uncommitted
   changes in Y", "draft PR Z opened for branch X", or "everything is
   pushed and in PR Z". With no GitHub remote or no `gh`, say the work is
   committed locally only.

## 3. Report

One short message:

- What this chat did, in one or two sentences.
- **Waiting on the owner**: at most three items, most blocking first (a PR
  to merge, a question to answer, an owner step from the Phase Log). Write
  "nothing" if there are none. Anything past three stays in the Phase Log.
- The last line names where the work is, exactly in this shape:
  `Next: open a new chat and type /resume (branch <branch>, PR <link>)`.
  With no branch or PR left open by this chat:
  `Next: open a new chat and type /resume`

## Rules

- Never merge or start new work from this skill.
- A failed push or docs check goes in the report. Never hide it.
