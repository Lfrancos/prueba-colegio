# Decisions

Behaviour chosen on purpose, especially where the code looks wrong to a
newcomer. Append-only. Newest at the bottom.

## What this file is for

`AGENTS.md` says how the codebase is built. This file says why it behaves
the way it does: the judgement calls that are invisible in the code and
that someone will otherwise "fix".

The entries that belong here share one shape: two places do the same sort
of thing differently, and the difference is intentional. That looks exactly
like a mistake unless someone wrote it down.

## Rules

**Before "fixing" an inconsistency**, in this order:

1. Search this file for the symbol or route.
2. `git log -S'<the exact line>' -- <file>` and read the commit bodies.
3. `git log --oneline -5 -- <the consumer>`. The reason often lives with
   the code that uses the result.

Empty on all three? Then it is drift. Fix it and add an entry saying so.

**Adding an entry:** one entry at the bottom per durable decision, in the
PR that makes it. Never rewrite, reorder or delete an entry. A decision
that replaces an older one gets a new entry that names the old one. Mark
the code with a comment `// DECISION D-00N: <one line>`.

## Template

```markdown
## D-00N — <what was decided, in one line> (YYYY-MM-DD)

**Where:** <files, routes or symbols>
**What looks wrong:** <what a newcomer would want to "fix">
**Why it is this way:** <the reason, and who decided>
**If you change it:** <what breaks, or what to check first>
```

---
