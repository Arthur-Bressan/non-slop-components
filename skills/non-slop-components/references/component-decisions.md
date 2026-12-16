# Pick a pattern by the job, not the library

Use the existing stack first. For a genuine gap, compare at most two
patterns. Reject any candidate that cannot meet the task, supported input,
states, layout, licensing, or integration requirements. Prefer the one with
the least interaction friction and maintenance. Never install a new
dependency just to imitate a demo.

| Need | Prefer when | Alternative and trade-off | Check |
| --- | --- | --- | --- |
| Choose one | Radio group when options are short and comparison matters | Native select when space is scarce; searchable combobox when users know what to look for in a long list | Labels, keyboard, empty search |
| Inspect an item | Inline detail when keeping context is important | Modal for a bounded interaction; page when the detail needs a URL; sheet only if fit and input support it | Back, focus, content at narrow width |
| Compare records | Table when columns must align | Stacked cards when records are read individually; keep a comparison view if required | Scan order, horizontal overflow, long values |
| Confirm a risky act | Explicit confirmation when reversal is not available | Prefer clear undo when safe; avoid interruption for reversible actions | Cancel, focus, accurate action label |
| Indicate waiting | Local progress for a short action | Skeleton for a known delayed structure, not every wait; error if retry is needed | No layout jump or invisible state |

Numbers of options are clues, not universal cutoffs. Example decision:
“Reuse the project's accessible radio group for four visible delivery
windows; a combobox hides the comparison and adds search the user doesn't
need.”

Record `need → chosen pattern → rejected alternative → verification`.
Leave catalog indexing and procurement to a separate step.
