# Review Triage Log

How each code-review finding was decided, so a settled point is never
argued twice. The `review-loop` skill appends one section per round.
Append-only.

## Shape of a section

```markdown
## Review — `<branch>` / <YYYY-MM-DD> / round N of the review loop on <plan> Phase N, diff `<base sha>...<head sha>`

### Implemented
| Date | Item | Change | Commit |
|------|------|--------|--------|

### Declined (won't implement)
| Date | Item | Reason |
|------|------|--------|

### Repeated / already-addressed findings
| Date | Item | Where it was settled |
|------|------|----------------------|
```

---
