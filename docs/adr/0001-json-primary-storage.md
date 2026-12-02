---
status: accepted
---

# JSON Primary Storage with Optional CSV Export

Cadence stores its live task records in a JSON file (`data/tasks.json`) rather than a flat CSV file, while offering a built-in export to CSV for spreadsheet users. JSON preserves exact data types (integers for IDs and effort minutes, explicit `null` values for unfinished completion dates and actual effort, and a top-level `next_id` counter so deleted task IDs are never reused) without CSV quoting or type-coercion edge cases.

## Considered Options

- **JSON primary + CSV export (chosen)**: Strict types, clean `null` handling, safe multi-character descriptions, and a single file for both tasks and `next_id`.
- **CSV primary**: Directly openable in spreadsheets and familiar for `pd.read_csv`, but represents missing values as empty strings, loses numeric types on reload, and requires a separate mechanism to prevent ID reuse after deletion.

## Consequences

- Loading into Pandas uses `pd.DataFrame(...)` over validated Task dictionaries instead of `pd.read_csv`.
- Users who want to inspect data in Excel or Google Sheets can run the built-in CSV export option from Data Tools.
