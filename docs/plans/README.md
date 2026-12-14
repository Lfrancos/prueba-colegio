# Plans

> **Empieza cada sesión aquí** (o escribe `/resume`, que lee esta página por ti). Es el tablero de
> todos los planes del repositorio. Las reglas de flow para este repositorio están en
> [AGENTS.md](../../AGENTS.md), sección «Workflow Adapter»: aquí Claude deja cada PR listo y el
> dueño de la carpeta lo une. Los títulos de las secciones quedan en inglés porque los comandos de
> flow los buscan por ese nombre.

## How this folder works

| Where | What lives there |
|-------|------------------|
| `docs/plans/*.md` | Plans with work still wanted: **Now** and **Next** below |
| `docs/plans/done/` | Finished or superseded plans, kept as history |
| This README | The single board: Now / To try / Next / Loose ends / Parked / Done |

**Rules**

1. Every plan opens with a `> **Plan status:**` line. Update it whenever
   the status changes. The status line is what people read, not ticked
   checkboxes.
2. When a plan finishes, `git mv` it into `done/`, keep its filename,
   update its status line, and move its row to Done.
3. Leftovers from a finished plan go to **Loose ends** (small, no plan
   needed) or **Parked** (a decision not to do it now).
4. A plan you decide not to build goes to **Parked** with a reason and a
   date. Nothing is deleted, so a parked idea can come back.
5. Docs that explain how something works are not plans. They live in
   `context/`.

Status legend: 🚧 in progress · ⏸️ waiting on the owner (a parked question;
the row stays in Now) · 📋 next (wanted, not started) · ✅ done ·
⏹️ superseded · 🅿️ parked (decided against for now)

---

## Now

The ordered queue. The agent takes the top row that is not waiting on the
owner.

| # | Plan | State | Next step |
|---|------|-------|-----------|

## To try

One entry per merged piece, with numbered steps the owner can follow in the
real app. When the owner says he tried one, the entry goes and the plan's
Phase Log gets a dated "checked by" line.

## Next

Wanted, not started. Not ordered.

| Plan | What it is |
|------|------------|

## Loose ends

Small things that need no plan. Date each one.

## Parked

Decided against for now, with the reason and the date.

## Done

| Plan | Finished |
|------|----------|

---

## Plan template

Version 2. The `align` skill writes plans in this shape from an interview
with the owner; later steps (slice, build, verify, review, ship, drive) read it
instead of asking again. Every section is required. Write "None" when a
section is empty, never delete it. Sections marked *(slice)* are filled by
the slice step, after the interview.

```markdown
# <Name> Plan

> **Plan status:** 📋 Next — <one line: what's done, what's next>. All plans: [index](README.md).

## Overview
What we're building and why, in the owner's words where he gave them (1–2 paragraphs).

## Current State
What exists today, with file paths, and the gap. Facts found in the code, not asked.

## Goals / Non-Goals
**Goals**
- …

**Non-Goals**
- … (what looks related but is out, with a one-line reason)

## The picture
First, the pictures Claude drew at the end of the interview of what it understood ("what I'm imagining": one mockup per screen or page the piece touches, or a flow diagram for work behind the scenes), approved by the owner, with the date. Then the images he gave or approved during the interview (a screenshot he drew on, a sketch, a reference), each as a link to a file in `docs/plans/assets/<slug>/` with one line saying what it shows. "None: words only, at the owner's request" when that is true.

## Decisions (YYYY-MM-DD, <owner>)
1. **<decision>.** <the answer, the owner's words in quotes when exact>. Why: <the reason>. (A decision added after the interview starts with its date.)

## What the agent decides alone, and where it stops
Adds to the standing lists in `AGENTS.md` §Workflow Adapter; never removes a stop.

**Decides alone:** …

**Stops (the piece parks for the owner):** …

**Merge:** el dueño de la carpeta revisa y une; Claude deja el PR listo. | (si aplica) El PR se abre después de que la persona vio <qué>, porque <por qué Claude no puede comprobarlo>.

## Acceptance criteria
Observable from outside by someone who did not build it, and each one fails today.
- **AC-1.** <what someone sees or can do>.

## Test seams
Where the automated tests go, following the adapter's test rules. No real database, no network.

## Implementation Plan
*(slice)* One phase per fresh session, each demoable.
### Phase 1: <name>
Blocked by: <phase, or nothing>.
Demo: <what can be shown when it is done>.
- …
- Satisfies AC-n.

## Owner checks
**Before it goes live (stops the merge):** None. | <what the owner must see or do himself first, in plain words, and why Claude cannot do it for him: a key only he has, a real payment, a look only he can judge>.

**After it is live:** what the owner tries, and how. Short.

## Open questions
None at alignment. A question found later parks the piece: the `park` skill writes it here, dated, with the recommendation and what each answer leads to.

## Testing Checklist
- [ ] AC-1 …

## Phase Log
<!-- append one entry per session: date, what landed (commits), what changed in the plan, owner checks for that phase -->
```
