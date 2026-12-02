---
status: accepted
---

# Computed Overdue Condition and Effective Priority

Cadence persists only `status` (`Pending`, `In Progress`, `Completed`) and `base_priority` (`Low`, `Medium`, `High`, `Critical`) on each task. Both `Overdue` and `Effective Priority` are computed at read time from `due_date` and today's date rather than stored on disk.

## Considered Options

- **Derived at read time (chosen)**: Never goes stale overnight when the application is closed, preserves the user's original Base Priority if a due date is later rescheduled, and keeps the stored status lifecycle to three simple stages.
- **Persisted `"Overdue"` status and mutated priority**: Simpler to read raw from disk, but requires a background sync or write-on-read pass every day and destroys the user's original priority choice after escalation.

## Consequences

- Raw JSON records never contain `"Overdue"` in the `status` field.
- Sorting, CLI display, CSV export, and Pandas analytics compute `is_overdue` and `effective_priority` consistently through `Task` methods.
