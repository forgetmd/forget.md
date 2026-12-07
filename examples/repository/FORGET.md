---
forget-md: 0.1
scope: repository
owner: example-org/example-repo
---

# FORGET.md

Coding agents working in this repository follow this file, alongside AGENTS.md.

## Never keep

- credentials
- contents of .env files
- traits-of-others   # no notes about contributors, only about the code

## Fade

- half-life: 30d   # code changes fast; stale conventions should fade
- archive-after: 7d

## Crystallize

- min-evidence: 2
- learn-from: outcomes   # a convention counts when a reviewer accepted it, not when it was proposed

## Erase

- on-request: delete
- deadline: 1d
- cascade: true
- audit: tombstone
- requests-from-others: honor
