# SPEC — Scope Creep Detector

## What it does

Takes a project's original contract scope (list of deliverables) and current work items,
and flags items that are out of scope. Deterministic keyword matching, no ML.

## What it does NOT do

- Does not connect to any project management tool
- Does not use an LLM
- Does not store project data
- Does not send notifications

## Input

```json
{
  "contract_scope": [
    "Design website homepage",
    "Implement contact form",
    "Set up hosting"
  ],
  "current_work": [
    "Design website homepage",
    "Implement contact form",
    "Set up hosting",
    "Add blog section",
    "Create social media graphics"
  ]
}
```

## Output

```json
{
  "in_scope": [
    "Design website homepage",
    "Implement contact form",
    "Set up hosting"
  ],
  "out_of_scope": [
    "Add blog section",
    "Create social media graphics"
  ],
  "scope_creep_detected": true
}
```

## Exit codes

- `0` — success
- `1` — invalid input (missing fields, wrong types)
- `2` — no work items to check

## Rules (deterministic, no ML)

### Scope matching
- A work item is "in scope" if it matches any contract deliverable
- Matching is case-insensitive substring match
- A work item is "out of scope" if it does not match any contract deliverable

### Scope creep detection
- If any work item is out of scope, `scope_creep_detected: true`
- If all work items are in scope, `scope_creep_detected: false`

## Constraints

- No external API calls
- No file I/O beyond reading stdin and writing stdout
- No secrets in output
- Deterministic: same input → same output
