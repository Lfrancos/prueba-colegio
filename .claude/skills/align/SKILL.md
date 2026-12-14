---
name: align
description: Interview the owner about a new piece of work, one question at a time, and write the result into the project's plan file so later sessions build without asking again. Use when the user runs /align, asks to align or grill on a feature, bug or idea before building, or when a board item has no plan yet. Writes the plan; never builds.
---

# Align

The first step of the workflow: align once, in writing, then build without
the owner in the chat. What this skill produces is the written record: the
decisions, what the agent may decide alone, where it must stop, criteria a
tester can observe, and the merge permission. Anything that stays only in
the chat is lost to the next session.

## 0. Read the project adapter

Read the project's `AGENTS.md` and find the `## Workflow Adapter` section.
It says where plans live, the plan template, the board, the standing
"decides alone / stops" lists, the sensitive areas, the merge rule, the test
setup and the language. Follow it over anything below. If the project has
no adapter, say it needs `/flow:setup` first and stop.

Then read, without asking anything yet:
- the board, and any existing plan for this item (if one exists, this is an
  update: ask only what changed or is missing);
- the standing lists in the adapter;
- the code and the living docs for the area this touches. Find the files,
  the current behaviour and the gaps. These are facts: never ask the owner a
  question the code can answer.

## 1. Start the plan file early

Before the first question, create the plan file from the template with the
status line `📋 Aligning — interview in progress (<date>)`, the Overview in a
line or two, and Current State filled from what you read. After each answer,
add it to `## Decisions` at once. An interrupted session then loses nothing.

## 2. The interview

- **One question per message.** Number them ("Question 4"). No total: you do
  not know how many there will be.
- **No question limit.** The interview runs as long as it takes for both
  sides to be sure what is being built. Asking now is cheap; a product
  question found mid-build parks the piece and costs the owner a day.
- **Each question has the same shape:** what needs deciding, in one line; why
  it matters and for whom; two or three options, one line each; "I recommend
  X because Y"; and "If you don't answer, I'll do X." Use the option picker
  (AskUserQuestion in Claude Code) with the recommendation as the first
  option, or plain numbered text when there is none.
- **Ask decisions, look up facts.** Ask what only the owner can decide: the
  problem and who has it, what users see, business rules, money, risk, data,
  what is out of scope, merge permission. Ask a technical choice only when it
  has a real trade-off the owner should weigh (a data model with migration
  cost, a new dependency, a paid service). Decide routine technical choices
  yourself and record them with a one-line reason.
- **Walk the tree.** Resolve a decision before asking what depends on it.
- **Summarise every five questions** ("So far: ...") and offer "say *enough*
  and I'll write the plan."

Cover all of these before playing it back, skipping what the plan or code
already answers:

1. The problem: what happens today, who it hurts, the last time it happened.
2. What success looks like from outside. These become the acceptance
   criteria, so push until each is something a person can see or do.
   When the piece changes something people see, get **the picture**
   (below) before writing criteria.
3. What is out of scope, even if someone asks for it.
4. The decisions the work forces (rules, permissions, failure behaviour,
   where it sits relative to other work on the board).
5. Additions to the standing "decides alone" and "stops" lists for this
   piece. Never remove a standing stop.
6. Sensitive areas. Work out from the files the piece will touch
   whether it enters a sensitive area the adapter lists. If it does, ask
   once, in plain words: what will be touched ("how people pay"), what
   could go wrong ("someone could be charged twice"), what Claude will
   do to avoid it, and whether Claude may build it. Record a yes as a
   dated Decision in the owner's words: build accepts nothing else as
   approval. On a no, that part goes to Non-Goals, or the plan is
   re-scoped around it.
7. What only the owner can do or see. Ask what must happen before this
   goes live that Claude cannot do for him: a key or account only he
   has, a real payment, a look only he can judge (a design, a text his
   customers read). Each becomes a "Before it goes live" line. Do not
   invent one: a check Claude can run itself is Claude's.
   When the piece reads or writes data and the adapter's "Test
   database" line says `missing`, say it here, in plain words, and offer
   the `prepare` skill's step 3 choice (set up a development database,
   recommended; use the real one at their own risk; or not now). Record
   the answer; do not let the build find it out.
8. The merge. The default is that Claude merges when every check passes,
   and the plan's `**Merge:**` line says so. Do not ask whether Claude
   may merge ordinary work: the owner cannot judge the code, and the
   checks are Claude's job. Ask only when the piece is in a sensitive
   area or has a "Before it goes live" line: "When it is ready, do I
   publish it once you have looked at X, or do you want something else
   first?" Record the answer.
9. What the owner wants to try once it is live.

### The picture

A sentence and a picture often disagree, and the picture is what the
owner meant. For anything visible, ask: "Do you have a picture of this
in your head? Show me any way you like." Offer, in this order, what the
session can do:

- **Draw on what exists.** Where the adapter names a safe place to run
  the app, take a screenshot of the screen as it is today and give it to
  him: "Here is how it looks now. Draw on it, or tell me what changes."
  He can paste back a marked-up image, a photo of a paper sketch, or a
  screenshot of another product that does it the way he likes.
- **Let Claude draw it.** From his words, draw a simple mockup (an
  inline visual when the session has a tool for it, otherwise a small
  HTML file he can open) and ask "Is this it?". Change it until he says
  yes. Two or three rounds are normal.
- **Words only**, when nothing visible changes or he prefers it. Say so
  in the plan.

Read every image he gives closely and say back what you see in it, one
line per change, so a misread shows up now. Whatever comes back here,
the playback (step 3) still ends with Claude's own picture of the whole
result. Save each image he gave or
approved under `docs/plans/assets/<slug>/` and link it from the plan's
`## The picture` section with one line on what it shows. Criteria about
how something looks point at these files.

## 3. Play it back, in words and in a picture

Words alone leave room for two people to imagine two different things.
The playback has two parts, in one message:

1. **What I understood**, one paragraph: the problem, who it is for, what
   success looks like, what is out, the key decisions, the merge
   permission.
2. **What I'm imagining**: a picture Claude draws of the finished
   result, from everything said in the interview, introduced as "This is
   what I picture when I put together what we talked about." Always
   draw it, even when the owner already gave images (then draw the
   result with those changes in place), and even when the piece is not a
   screen:
   - **Something people see:** one mockup per screen, page or piece the
     work touches, as many as it really needs and no more: one picture
     when one screen changes, several when it spans several. Each with
     the real labels, buttons and example data from the interview, in the
     product's look where the code shows it (its colours, fonts, layout).
     Open with the map, in plain words: "I'll add this card here, change
     this page there, and create this new page", then one picture per
     item, in that order, each titled with where it lives in the app. A
     piece that touches three pages and shows one leaves two pages to
     guesswork: draw them all.
   - **Something that happens behind the scenes** (an automation, a
     notification, a rule): a simple diagram of the flow, who does what,
     what triggers it, what each person receives, one example walked
     through it.
   - Mark on the picture, with short notes, what is new and what stays
     as it is today.

   Draw it as an inline visual when the session has a tool for it,
   otherwise as a small self-contained HTML file the owner can open
   (save it under `docs/plans/assets/<slug>/`), and say how to open it.

End with "Is that it, or are you picturing something different? You can
tell me, or draw on it." The owner corrects the picture or the words:
change the picture, say back each change in one line, ask about anything
the correction opens, and show the new version. Two or three rounds are
normal. A correction that changes a decision updates `## Decisions` at
once. The interview ends only when the owner confirms both.

Save each approved picture as
`docs/plans/assets/<slug>/understood-<screen>.<ext>` (keep earlier rounds
as `-v1`, `-v2`...) and put them first in the plan's `## The picture`,
one line each saying which screen it shows, marked "approved by <owner>
on <date>". They are the images build, verify and ship compare against.

## 4. Write the plan

Fill every template section. Write "None" for an empty one; never delete a
section.

- **Decisions**, dated, in the owner's words where exact, each with a reason.
- **Acceptance criteria** `AC-1`, `AC-2`...: observable from outside by
  someone who did not build it. For each one, check the code and confirm it
  fails today; if one already passes, it is not a criterion, so drop or
  rewrite it.
- **Test seams**: where automated tests go, following the adapter's test
  rules.
- **Implementation Plan**: leave the line "To be sliced." The slice step
  fills it.
- **The picture**: the approved "what I'm imagining" pictures first, one
  per screen, then
  the other saved images, one line each. "None" only when the owner
  explicitly asked for words only.
- **Owner checks**: "Before it goes live" and "After it is live", short.
- **Open questions**: "None at alignment" or the dated list. A question
  that comes up later parks the piece through the `park` skill.

Then set the status line to `📋 Next — aligned <date>; next: slice` and add or
update the item's row on the board.

## 5. Close the chat

This chat ends here. It is full of the interview, and the next step
works better from a new chat that reads only the plan. That is also the
test of the plan: whatever the next chat needs must be written in it.

1. Do not slice, build or branch for code. Commit the plan and the board
   row on a `docs/<slug>` branch.
2. If the `resume` skill started this interview and the board still
   needs its Reorganize step, do that now.
3. Run the `wrap` skill. It pushes the branch, opens the plan's draft PR
   and writes the closing line.

Final message, short, one message together with wrap's report: where
the plan is, the number of decisions and criteria, anything parked in
Open questions, and any choice you made alone that the owner should
know. Then say the interview is finished and the rest happens in a new
chat, with the two ways to go on there: `/drive` for Claude to do
everything, `/resume` to go step by step. The last line is wrap's
`Next: open a new chat and type /resume ...` line.

Never end with a question, and never offer to go on in this chat
("shall I continue with the phases?"). If the owner asks to continue
here, do not start: say once, in plain words, that the next step starts
in a new chat and why, and give him the closing line again.
