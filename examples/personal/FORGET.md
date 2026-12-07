---
forget-md: 0.1
scope: personal
owner: Example Person
updated: 2026-12-06
---

# How my agents must forget

This file applies to every AI agent that keeps memory about me.

## Never keep

- credentials
- government-ids
- payment-numbers
- health-of-others
- traits-of-others
- anything my children tell an agent

## Fade

- half-life: 90d
- half-life.preferences: 180d   # how I like answers changes slowly
- archive-after: 30d
- expire-after: 1y

## Crystallize

- min-evidence: 3
- min-span: 7d
- confidence-floor: 0.5
- learn-from: outcomes
- approval: propose

## Retrieve

- max-items: 5
- include-recent: 1
- scope: same-context   # work memory stays out of family conversations
- show-provenance: on-request

## Erase

- on-request: delete
- deadline: 7d
- cascade: true
- audit: tombstone
- requests-from-others: honor
