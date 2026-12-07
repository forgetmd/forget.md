# How FORGET.md fits with existing work

FORGET.md is a **policy layer**. It doesn't define how memory is stored (that's the IETF PAMSPEC draft) or who owns the memory file (that's Block's me.md). It defines the rules those systems apply when they decide what to forget. This page maps each FORGET.md section onto both, so an implementer can see where the rules attach.

Status of this mapping: written on 2026-12-06 from the public text of PAMSPEC `draft-infantado-agent-memory-architecture-00` and the me.md README. me.md's `PROVENANCE.md` and `REVOCATION.md` were not reviewed and may cover more than shown here. Corrections are welcome.

## Summary

| FORGET.md | PAMSPEC (storage and lifecycle) | me.md (ownership) | What FORGET.md adds |
|---|---|---|---|
| Never keep | Data minimization; avoiding incidental third-party information | Context stays in its scope | A named, portable list of categories the owner sets, with `traits-of-others` always on |
| Fade | Lifecycle state `archived`; retention state `expired` | — | *When* items move: confidence half-life, archive and expiry timings |
| Crystallize | `Promote` operation; validation states `unverified` / `corroborated` | Agent-inferred changes require a proposal | *When* promotion is allowed: evidence threshold, time span, learning from outcomes |
| Retrieve | Only `active` objects in default retrieval; scope filters | Context stays in its scope | How much may enter one context; preferences never widen scope |
| Erase | `Delete` and `Redact` operations; availability state `deleted`; tombstones; retention state `legal_hold` | Deleted means deleted | Deadline, cascade to derived items, erasure requests from people named in memory |
| Audit record (6.3) | Append-only Event Ledger, separate from object history | — | Rule that erasing memory never erases the record of what was authorized |

## Section by section

### Never keep → PAMSPEC write path, me.md scope

PAMSPEC asks implementations to minimize data and avoid incidental third-party information, but leaves *what counts* to each implementation. A conforming PAMSPEC memory service can enforce FORGET.md by rejecting any write that falls in a `Never keep` category before it creates a Memory Object. Nothing reaches `scratch`.

me.md keeps context within its scope. FORGET.md adds a list that applies across every scope.

### Fade → PAMSPEC `archived` and `expired`

| FORGET.md key | PAMSPEC effect |
|---|---|
| `archive-after` | Lifecycle `active` → `archived` for an episode with no open items |
| `half-life` | No PAMSPEC equivalent. Lowers the memory system's assessed confidence. PAMSPEC keeps source confidence and assessed confidence separate, so the decay applies to the assessed value only |
| `confidence-floor` (in Crystallize) | Items below the floor leave default retrieval, for example `active` → `deprecated` |
| `expire-after` | Retention state → `expired`, then `pending_deletion` |

### Crystallize → PAMSPEC `Promote`, me.md proposals

PAMSPEC defines `Promote`, which turns working memory into a canonical type such as a claim or summary, linked to its source. It doesn't say *when* promotion is warranted. FORGET.md supplies that rule: at least `min-evidence` independent episodes over at least `min-span`, learned from outcomes by default.

`approval: propose` matches me.md's rule that agent-inferred changes require a proposal, and adds a fixed requirement: every promoted item carries provenance and confidence (PAMSPEC `provenance`, `source_confidence`).

### Retrieve → PAMSPEC retrieval defaults

PAMSPEC already restricts default retrieval to `active` objects and applies scope filters before disclosure. FORGET.md adds a numeric cap (`max-items`), the recency allowance (`include-recent`), and the fixed rule that preference memory never widens what an agent may do.

### Erase → PAMSPEC `Delete`, me.md "Deleted means deleted"

| FORGET.md key | PAMSPEC effect |
|---|---|
| `on-request: delete` | `Delete` → availability `deleted` (terminal) |
| `on-request: retire` | Retention `legal_hold`, or lifecycle `deprecated`, with the item kept out of retrieval |
| `cascade: true` | Apply `Delete` to every object whose `transformation_parent` chain leads to the erased object |
| `audit: tombstone` | Keep PAMSPEC's content-free tombstone and Event Ledger entry |
| `deadline` | No PAMSPEC equivalent |
| `requests-from-others: honor` | No PAMSPEC or me.md equivalent; the draft defines no consent model for people named in memory |

## What is new in FORGET.md

As far as this review found, these points are covered by neither PAMSPEC nor me.md:

1. **A portable forgetting policy set by the owner**, combined across personal, organizational and repository files so the strictest rule wins.
2. **Evidence thresholds for consolidation**: `min-evidence`, `min-span`, and the rule that confidence fades before a value changes.
3. **Learning from outcomes**: what the owner did after a response, not only what they said.
4. **Preference memory kept separate from content memory**, with preferences barred from widening an agent's permissions.
5. **People who appear in memory without using the system**: no traits recorded about them, and the right to ask for erasure.
6. **An erasure deadline and cascade to derived items.**

Research on forgetting mechanisms (decay functions, retention schemas, lifecycle policies) is active. FORGET.md doesn't compete with those mechanisms; it gives the owner a portable way to set the parameters they use.
