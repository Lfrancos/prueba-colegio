---
name: ship
description: Close a built, verified and reviewed phase and merge it - check every gate on the head commit, put together the before-and-after evidence, mark the PR ready, merge when nothing real stands in the way and the go-ahead exists (the plan grants it, or the owner says "merge"), then check that it went live. Use when the user runs /ship, says "merge", "merge it", "publish it" or "ship it", after the review loop ends clean, or when a plan's next step says "ship".
---

# Ship

The last step of the workflow: align → slice → build → verify → review →
**ship**. Claude merges. The owner is not asked to judge code he cannot
judge: Claude checked it, and says so with evidence. The owner is asked
only where his answer changes something.

## What stops a merge, and what does not

Three things, and nothing else:

1. **A gate is red** (section 1). That is Claude's to fix, not the
   owner's to approve. Send the piece back to the step that fixes it.
2. **Something only the owner can do or see is still open** for this
   piece: an owner step (a key to add, an action in an account), an
   unanswered parked question, or a "Before it goes live" check the plan
   names. Say in plain words what it is, why Claude cannot do it for
   him, and exactly what he does. When he says it is done, go on.
   A change to the real database's structure (a new table, column or
   index that a migration or a schema push must apply on production) is
   not a command for the owner to run: when the adapter names a
   production approval gate, tell the owner in plain words what it adds
   and why, and start it for the PR's branch once he approves (his tap
   in GitHub where the gate has required reviewers, otherwise his
   written "go", quoted in the run). Go on once the run has passed,
   after reading its log for the database it named and what it
   changed, and tell the owner both in one line. Without a gate, say
   once that `/prepare` can set one up so this never needs his
   computer again.
   When two open pull requests each add an entry at the bottom of an
   append-only log (decisions, triage) and one merges first, merging
   the base into the other conflicts there: keep both entries, the
   lower-numbered one first, and change neither.
3. **No go-ahead yet.** The go-ahead is the plan's `**Merge:**` line
   granting it, or the owner saying "merge" (in any words) in the chat.

The owner saying "merge" always settles 3. It never settles 1 or 2:
answer with what is still open in one or two plain sentences and what
you are doing about it, never with a bare refusal. A sensitive area was
already asked about in the plan's interview; do not ask again here.

## 0. Read

1. `AGENTS.md`: the `## Workflow Adapter` (merging, what a merge does
   here, the production check, commands, board, evidence folder, how to
   talk to the owner).
2. The plan: the phase, its criteria, the `**Merge:**` line, "Before it
   goes live", Open questions, and the Phase Log entries of build, verify
   and review for this phase.
3. The PR for the branch (`gh pr view`), its checks and its head commit.

## 1. Check the gates, on the head commit

Each gate cites its evidence. A red gate sends the piece back to the
step that fixes it (build, verify or the review loop); in a chat, say so
in one plain sentence and do it, without asking.

- **Tests:** the full suite, run now on the head. Lint and typecheck as
  the adapter names them.
- **Verify:** a report in the evidence folder with verdict PASS for this
  phase, and no code commit after the commit it tested. A change after
  it (a review fix) means verify runs again first.
- **Review:** the triage log has this branch's last round, ending with no
  Must-fix open.
- **Docs:** the adapter's docs check passes, and every line the diff made
  false in `AGENTS.md` or the living docs is fixed.
- **CI:** every check on the PR's head commit has finished green. With
  no CI in the repository, the local runs above stand in; say so.

## 2. Put the evidence together

The owner should see that it works without reading code.

- **Pictures:** for every criterion a person can see, the "before"
  picture build saved and the "after" picture verify saved, side by
  side, from the phase's evidence folder. If one is missing and a safe
  place to run the app exists, take it now.
- **What changed that cannot be photographed:** one plain sentence each
  ("the monthly report now adds up hours past midnight correctly; I
  checked it with three cases").
- **What I checked:** tests run and passed (the count), each criterion
  with its result, the review rounds and what they fixed. Short.

## 3. Write it down and mark the PR ready

In one commit on the branch (`docs(plans): <plan> phase N ready to ship`):

- **A "To try" entry on the board:** the plan, the phase, and numbered
  steps a person follows in the real app to see what changed, taken from
  the phase's demo line and the plan's Owner checks.
- **The plan:** a Phase Log line (date, gates passed with their evidence,
  "ships as PR #N"). If this was the plan's last phase, set the status
  line to `✅ Done (<date>)`, `git mv` the plan into the `done/` folder
  keeping its filename, and move its board row to Done. Otherwise the
  status line and board row name the next phase: "Phase N shipped;
  next: build Phase N+1".

Push, then mark the PR ready (`gh pr ready`). Rewrite its description:
what the user gets, the before and after pictures (as image links to the
files at the head commit), the criteria with their results, the report
path, the triage summary, and the "To try" steps. Wait for CI on this
commit.

## 4. Merge

Go through "What stops a merge" in order.

- **Something of the owner's is open:** do not merge. Tell him what, in
  plain words, with the evidence of section 2, and end with the one
  thing he does. Result: WAITING.
- **The go-ahead exists** (the plan grants it, or he already said
  "merge"): merge.
- **No go-ahead, and the owner is in the chat:** show the evidence of
  section 2 and ask one question in plain words, for example "Everything
  passed and here is how it looks. Shall I publish it?", with what
  publishing does here (the adapter's "what a merge does" line). On a
  yes, merge.
- **No go-ahead, and nobody is in the chat** (a drive run): leave the PR
  ready. Result: WAITING.

To merge: squash-merge the PR and delete its branch (`gh pr merge
--squash --delete-branch`), with the PR title as the commit subject.
Never merge with a red or pending check, never force anything, never
push to the base branch directly.

## 5. After the merge

- Where the adapter names a production check (a deployment to watch, a
  URL that must answer): wait for the deployment of the merge commit and
  run it. Passing: tell the owner in one plain sentence that it is live,
  and give him the "To try" steps.
- **It broke.** The deployment failed, or the check fails where it
  passed before the merge. If the merge changed no data and no later
  merge is on the base branch: open a PR that reverts the merge commit,
  merge it when its checks pass, confirm the check passes again, and
  tell the owner in plain words what happened and that the site is back
  as it was. Add a dated Phase Log line and set the status line and
  board row to `reverted; next: build`. If data changed or a later merge
  is on the base, do not revert: tell the owner at once what is broken
  and what you recommend. Result: REVERTED.
- With no production check named, say that the change is merged and how
  to try it.

## Result line

End the final message with `RESULT: MERGED | WAITING | BACK <step> |
REVERTED`, the PR link and the commit, so a drive run can route on it.

## Rules

- A gate without evidence is not met. "It passed earlier" is not
  evidence for the head commit.
- Never ask the owner to approve something he cannot judge. Decide it,
  and write the reason in the Phase Log.
- Never treat a question as a guardrail. A guardrail is a gate Claude
  checks, or a thing only the owner can do or see.
- One go-ahead covers one merge. A "merge" said for this PR does not
  carry to the next.
