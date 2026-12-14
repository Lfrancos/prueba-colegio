---
name: slice
description: Cut an aligned plan into phases that each fit one fresh session, can be demoed on their own and declare what blocks them, then write them into the plan's Implementation Plan without waiting for approval. Use when the user runs /slice, asks to slice or break up a plan, or when a board item says "next: slice". Writes the phase list only; never builds.
---

# Slice

The second step of the workflow: align → **slice** → build → verify →
review → ship. The align step left a plan with decisions, acceptance
criteria and test seams. This step turns it into phases a build session
can pick up cold, one at a time. The phases live in the plan file, not in
an issue tracker.

## 0. Read, without asking

1. The project's `AGENTS.md` and its `## Workflow Adapter` section: where
   plans and the board live, the plan template, branch and commit rules,
   test rules, the merge rule. Follow it over anything below.
2. The plan named in the argument, or the one the board says is next for
   slicing. All of it: decisions, "decides alone / stops", acceptance
   criteria, test seams, open questions.
3. The code the plan touches, and the living doc for that area. Read
   until you know where each criterion would be implemented and tested.

If the plan is not aligned (no acceptance criteria, or its status line
says aligning), stop and say it needs `align` first. If it has open
questions that a phase depends on, say which phase they block; if that is
Phase 1, the plan is parked (the `park` skill) until they are answered.

## 1. Look for prefactoring

"Make the change easy, then make the easy change." Note any refactor that
would make the phases simpler (a function that needs a seam, a component
too big to test, a shared helper to extract). A prefactor changes no
behaviour and is checked by the existing tests still passing plus any new
test at the seam it creates. When it needs a session of its own it becomes
the first phase; when it is small it opens the phase that needs it, and
that phase says so. Skip this when nothing earns it; say so.

## 2. Draft the phases

Each phase is a **vertical slice**:

- It cuts a narrow but complete path through every layer it needs (data,
  server, UI, tests), not one layer of the whole feature.
- When it is done, something can be shown or checked on its own: the
  **demo**, in one or two lines a person can follow.
- It fits one fresh session: the build step reads only the plan and the
  area's living doc, so a phase that needs more than that is too big.
- It names the acceptance criteria it satisfies (`AC-n`). Every criterion
  belongs to exactly one phase; a criterion spread over two phases is a
  sign to re-cut.
- It names what blocks it: earlier phases, an owner step, or "nothing".
- Each criterion it satisfies must fail at the commit the phase starts
  from. If one already passes, the phase or the criterion is wrong.

A **wide refactor** (one mechanical change that breaks many call sites)
is the exception: sequence it expand → migrate in batches → contract, each
its own phase, green between batches.

Keep within the plan. A phase must not decide anything the plan left to
the owner. If slicing reveals such a decision, it is a product question:
write the phases anyway, mark the phase it blocks, and park that phase
with the `park` skill. Phases before it can still be built, and the
plan's next step stays the first of them.

## 3. Decide the list

The phase list is the agent's choice: no approval round. Check it once
against the rules in step 2 (every criterion in exactly one phase, each
phase demoable and one session long, blockers named), then write it. The
owner can change it afterwards, and his change is a dated decision in the
plan.

## 4. Write it

Replace the plan's `## Implementation Plan` section with the phases, in
the template's shape:

```markdown
### Phase N: <name>
Blocked by: <phase, owner step, or nothing>.
Demo: <what can be shown when it is done>.
- <what it delivers, from the user's side; files only when they encode a decision>
- Satisfies AC-n.
```

No line-by-line implementation lists and few file paths: they go stale.
A path is fine where the plan already names it or where it is the
decision (the seam a test sits at).

Then:
- Status line: `📋 Next — sliced <date> into N phases; next: build Phase 1`.
- The board row: next step "Build Phase 1".
- A Phase Log line: date, number of phases, the reason for any cut that
  was not obvious, anything parked.

## 5. Stop

Do not branch for code, build or open a PR. Commit the plan and board
change on the plan's `docs/<slug>` branch. Final message, short: the phase
list in one line each, anything parked, and the next step (build Phase 1,
in a fresh session). Never offer to build in this chat, and do not end
with a question: in a chat the owner started, run the `wrap` skill and
end with its closing line.
