---
name: build
description: Build one phase of a sliced plan, test first, in one session - a branch, tests at the plan's seams that fail before the change and pass after, one commit, a phase log line, and the branch pushed with a draft PR. Use when the user runs /build, says "build phase N of <plan>", or "continue <plan>" when its next step is a build. Never marks the PR ready or the plan done.
---

# Build

The third step of the workflow: align → slice → **build** → verify →
review → ship. One phase per session. The plan already holds every
decision; this step turns one phase into code without asking the owner
anything the plan answers.

## 0. Read, and only this

1. `AGENTS.md`: the critical rules, the sensitive areas and the
   `## Workflow Adapter` (branches, commits, commands, test rules).
2. The plan: decisions, "decides alone / stops", the acceptance criteria
   of this phase, the test seams, open questions.
3. The living doc for the area, and the code the phase touches.

Pick the phase: the one named, else the first phase whose blockers are
done. State its name and criteria before starting.

- A blocker that is not done: build the blocker first, or take the next
  plan in the queue if the blocker waits on the owner.
- An open question in the plan that blocks this phase, or a "stops" item
  the plan does not already grant (a product question, a credential, an
  action in an external account): call the `park` skill and stop. An
  entry with an *Answered* line under it is closed. An unanswered entry
  already marked *Parked* is not parked again. In a chat with the owner,
  show him the question so he can answer now, and on an answer follow
  the `park` skill's step 5.
- A sensitive area the adapter lists needs the owner's approval upfront.
  Only a dated Decision in the plan, in his words, that approves building
  it counts. With one, build it. Without one, call the `park` skill and
  stop.

## 1. Branch

Create or reuse the branch the adapter names (`feat/<plan-slug>` or
`fix/<plan-slug>` from an up-to-date base branch). If the session was
handed a different branch by its environment, say which one you use and
why. Start from a clean tree; never carry unrelated changes in. If the
plan lives only on a `docs/<slug>` branch, start from that branch so the
plan comes along.

## 2. Confirm the criteria fail

For each criterion of the phase, check the code at this commit and say in
one line why it fails today. One that already passes means the plan no
longer matches the code: add a dated note to the plan saying what passes
and since which commit, and go on with the rest. If that changes what the
owner decided (the criterion was the point of the phase), park the phase
with the `park` skill.

**The "before" pictures.** For each criterion a person can see, and
where the adapter names a safe place to run the app, open the screen it
is about at this starting commit and save a screenshot as
`<evidence folder>/<plan-slug>-phase-N/before-AC-n.png`. Verify takes
the matching "after" picture and ship shows the pair to the owner. With
no safe place to run the app, skip this and say so in the Phase Log.

Also check that each criterion can be met as written. Every page, field,
button or flow it names must exist in the code, or this phase or a done
blocker must build it.

- If a later phase builds it, the phase order is wrong. Fixing the order
  is technical, so fix it where the "blocked by" edges allow, log the
  reason, then go back to §0 and build the phase that is now first.
- If git history or the plan shows the thing was renamed or moved, add a
  dated note to the plan and go on. Your own sense that another page
  "means the same thing" is not enough.
- Otherwise meeting the criterion means choosing what the user gets
  instead, and that choice is the owner's. Do not pick the nearest thing
  that exists. Call the `park` skill.

When a question is parked, build only the code whose behaviour no answer
could change. Code is touched by the question when any of its options
would change what that code does, when it shows, or what it checks.
Touched code waits for the answer.

## 3. Test first, one slice at a time

The seams are the ones the plan names. Do not add a test at a seam the
plan does not list; if one is needed, add it to the plan's Test seams
with a one-line reason and say so in the final message.

The loop, per behaviour:
1. **Red.** Write one test at a seam for one behaviour the criteria need.
   Run that file; watch it fail for the right reason (an assertion, not a
   typo or a missing import).
2. **Green.** Write only enough code to pass it. Run the file again.
3. Next behaviour. No speculative code for later tests.

What makes a test worth keeping:
- It checks behaviour through the public interface (what renders, a
  function's output, an endpoint's response), never internals. It
  survives a refactor that keeps behaviour.
- Expected values come from the spec or a known-good literal, never
  recomputed the way the code computes them.
- Mocks only at system boundaries (the database, network, time, the
  browser); never mock the module under test or its own collaborators.
- The name reads as the behaviour: "shows Retry after the second failure".

A project with no test runner yet: the first phase that needs tests adds
the smallest runner setup for the stack, as part of that phase, and the
adapter's Tests and Commands lines are updated in the same commit. A new
dependency the plan did not name is a stop, asked once per plan.

A prefactor the plan puts at the start of a phase comes first, before any
new behaviour: the existing tests stay green, plus a test at the seam it
creates. Refactoring for cleanliness belongs to the review step.

## 4. Keep it honest as you go

- Run the single test file after each change, the adapter's typecheck and
  lint on the files you touch, and the full suite once at the end. Where
  the repository already has errors elsewhere, compare against the
  starting count instead of demanding zero.
- Sort anything the plan does not give with the `park` skill's step 0
  before choosing. If step 0 calls it technical, choose it and write the
  reason in the Phase Log. If it calls it a product question, never
  invent or reword the answer: commit the code no answer could change
  and call the `park` skill.
- Settle every doubt about whether something is the owner's before the
  commit, and never pass one on. A sentence like "this is a product
  question if ..." means the work is not done. Read the code, or try it
  in the adapter's real-app environment, until the "if" has an answer. A
  try there may read data and add test data. A try that deletes or
  rewrites data is a standing stop, so park instead. When that
  environment is the real database at the owner's own risk, follow the
  adapter's "Test database" rules to the letter.
- Follow the project's rules in `AGENTS.md`.

## 5. Docs in the same commit

If the change makes a line in `AGENTS.md` or the living docs false, fix
that line. A durable decision the plan did not record gets one entry at
the bottom of the decision log. Run the adapter's docs check.

## 6. One commit, one log line

- First reread everything you decided alone in this session against the
  `park` skill's step 0. Anything step 0 calls a product question goes to
  the `park` skill, not into the commit as "decided alone". A park found
  here ends the build with the `park` skill's steps instead of the rest
  of §6 and §7: first undo the code the question touches; the `wip`
  commit keeps only what no answer could change.
- One commit for the phase, in the adapter's commit style (by default
  `feat(<area>): <what the user gets>`), with a body naming the plan, the
  phase and the criteria.
- A Phase Log entry in the plan: date, phase, commit, the tests added
  (file and count), the full-suite result, any seam or open question
  added, and what to check in the real app (the phase's demo).
- Board row and status line: "Phase N built; next: verify".

## 7. Push, draft PR, stop

Push the branch, and if it has no PR yet, open one as a **draft** at this
first push: title `<type>(<area>): <plan> phase N` and a body naming the
plan, the phase, its criteria and "Not ready: verify, review and ship
come next". Work in flight is then visible on GitHub. If the branch
already has a PR, the push updates it. With no GitHub remote or no `gh`,
say so and leave the branch local.

Do not mark the PR ready, merge it, or mark the phase or plan done.
Final message, short: branch, draft PR link, commit, tests added and the
suite result, criteria the phase targets, anything parked, and the next
step (verify Phase N).
