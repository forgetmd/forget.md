---
forget-md: 0.1
scope: organization
owner: Example Corp
updated: 2026-12-06
---

# Memory policy for agents acting for Example Corp

Agents deployed by Example Corp follow this file. An employee's personal FORGET.md can tighten it but not loosen it.

## Never keep

- credentials
- government-ids
- payment-numbers
- health
- health-of-others
- traits-of-others
- location-history
- customer data outside the ticket it belongs to

## Fade

- half-life: 60d
- archive-after: 14d
- expire-after: 180d

## Crystallize

- min-evidence: 5
- min-span: 14d
- confidence-floor: 0.6
- learn-from: outcomes
- approval: propose

## Retrieve

- max-items: 5
- include-recent: 1
- scope: same-context   # one client's memory never appears in another client's work
- show-provenance: always

## Erase

- on-request: retire     # legal hold; Legal converts to delete when the hold ends
- deadline: 30d
- cascade: true
- audit: tombstone
- requests-from-others: honor
