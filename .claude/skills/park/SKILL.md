---
name: park
description: Park a piece that cannot go on without the owner (a product question, or an owner step such as a credential or an action in an external account). Writes the question, the recommendation and what each answer leads to into the plan, marks its status line and board row as parked, commits and pushes the work, sends one notification, and names the next plan in the queue. Every step skill calls it instead of asking mid-step. Use when a step hits something only the owner can decide or do, or when the user runs /park.
---

# Park

Every step skill (slice, build, verify, review loop, ship) calls this
procedure when the piece cannot go on without the owner. The owner keeps
deciding the product, and the rest of the queue keeps moving while he
does. `/resume` shows every parked question before anything else.

## 0. Is it the owner's?

Read the standing lists in the project's `AGENTS.md` `## Workflow
Adapter` ("What the agent decides alone, and where it stops") and the
plan's own lists.

- **Technical choice** (how to build it, which fix, file layout, a test
  seam, the phase list, test data missing in a test environment): not
  parked. Decide it, write the reason in the plan's Phase Log, and go
  on. Following a product rule that already exists in the app (who may
  delete in project settings applies to a new delete button there) is a
  technical choice too; inventing a new one is not.
- **Product question**: what users see, a business rule, money, risk,
  data, scope, or anything that changes what the owner decided in the
  plan. That includes a criterion the code cannot meet as written,
  because it names a page, field or flow that does not exist and no
  phase builds it. Choosing the nearest thing that exists rewrites his
  criterion. A thing that git history or the plan shows was only moved
  or renamed is not this case, and gets a dated note instead. It also
  includes a risk to users' data that neither the code nor a try in a
  test environment can rule out. A try there may read data and add test
  data, never delete or rewrite it. Park it, even when you have a
  recommendation. Never act on your own recommendation for a product
  question.
- **Owner step**: something only the owner can do, from the standing
  "stops" list (a key or credential, an action in an external service account,
  his written yes to close with a BLOCKED criterion, his approval
  upfront to build a sensitive area). Park it the same way.

A PR that is finished and waits only for the owner's go-ahead or his
look before it goes live is not parked. Ship leaves it ready, and
`/resume` lists it under PRs waiting with what he needs to do.

Every owner step is written so the owner can do it from his phone: one
answer, one tap (an approval in GitHub, a button in a service), or a key
pasted where Claude never sees it. A step that needs his computer every
time, such as a command against the real database, is a gap in the
workflow, not an owner step: write in the Open question what would
remove it (usually a production approval gate, which `/prepare` sets up)
and recommend it.

## 1. Write it in the plan

Use the newest copy of the plan: the one on the piece's branch.

Append to `## Open questions`:

```markdown
- **<YYYY-MM-DD>, Phase N <step>: <the question in a few words>.**
  *Parked, waiting on <owner>.*
  <What needs deciding or doing, and why the piece cannot go on without it.>
  Options: (a) <option>: <what happens next>. (b) <option>: <what happens next>.
  Recommendation: <option>, because <reason>.
```

- Each option says what the agent does on that answer, so the answer
  alone is enough to resume.
- For an owner step, one option is enough: what the owner does, where,
  and what the agent does once it is done.

Then:

- **Status line:** `> **Plan status:** ⏸️ Parked on <owner> (<date>):
  <the question in one line>. Resume at Phase N <step>.` Keep the rest
  of the line's history after it.
- **Board row:** state `⏸️ Parked (<date>)`, next step `Waiting on
  <owner>: <the question in one line>`. The row keeps its place in the
  Now queue; it does not move to the board's Parked section, which is
  for plans decided against.
- **Earlier phases still buildable** (slice found the question in a
  later phase): the status line and board row keep the next buildable
  phase as the next step and add `Phase K parked on <owner>`. The row
  waits on the owner only once the build reaches Phase K.
- **Phase Log:** one dated line: what was done before parking, the
  question, and the commit the work is on.

## 2. Save the work

Nothing waits only in the chat or the working tree.

1. Commit any work in progress on the piece's branch
   (`wip(<area>): <plan> phase N, parked`), then the plan and board
   change (`docs(plans): park <plan> phase N`).
2. Run the adapter's docs check.
3. Push. A parked piece must be visible to `/resume` from any
   machine. If the branch has no PR yet, open a draft PR: with the
   `build` skill's title and body when it holds code, or titled
   `docs(plans): <plan>, parked on <owner>` when it holds only the plan.

## 3. Notify the owner once

When the owner is not in the chat and the session has a push
notification tool (Claude Code's `PushNotification`), send one, under
200 characters, one line, no markdown:

`Parked <plan> phase N: <question>. I recommend <option>. Answer in /resume.`

One notification per park; routine progress sends nothing. If the tool is
missing, as it is for an agent another session started, put the exact
line in your final message under "Notification to send", and the session
that started you sends it. When the owner is in the chat, the message of
step 4 is the notification.

## 4. Move on

The step ends here for this piece. Do not keep building around the
question. Say in two lines what was parked and why, then name the next
plan in the queue and its next step. If the owner is there and answers at
once, go to step 5 and continue.

## 5. When the answer comes

Usually in `/resume`, sometimes in any chat. Write the answer on the
piece's branch, where the question is, even when the chat runs on another
branch. If that branch is gone, start `docs/<slug>` from the base branch
and write it there:

1. Add the answer as a dated decision to the plan's `## Decisions`, in
   the owner's words where exact, with the reason.
2. Under the question in Open questions, add `*Answered <date>, Decision
   N: <answer>.*`. Never delete the question.
3. Status line and board row go back to the step named in "Resume at",
   or lose their "Phase K parked" note. The row stays where it is in the
   queue.
4. A Phase Log line: the answer and where the piece resumes.
5. Commit (`docs(plans): <plan> answer to phase N question`), run the
   docs check and push the piece's branch.

## Rules

- One question per parked entry. Two independent questions are two
  entries and one notification naming both.
- Never park a technical choice to avoid deciding it.
- Never delete or rewrite earlier Open questions or Phase Log entries.
