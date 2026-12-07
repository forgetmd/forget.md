# FORGET.md Specification

**Version:** 0.1 (draft)
**Date:** 2026-12-06
**Editor:** Lucas E. Wall (Almma, Inc.; The Catholic University of America)
**Canonical URL:** https://forgetmd.org
**Status:** Public draft for comment. Not yet implemented by any agent other than the reference validator.

## 1. Purpose

AI agents now keep memory across sessions. The files and protocols that exist for that memory say what an agent should remember (AGENTS.md, CLAUDE.md, MEMORY.md, me.md) or how memory is stored (the IETF PAMSPEC draft). None of them lets the person the memory is about state **how the agent must forget**.

FORGET.md is that file. It is a short, human-written policy that any memory system reading it must obey. It governs five things:

| Section | Question it answers |
|---|---|
| **Never keep** | What may never be written to memory at all? |
| **Fade** | How does unconfirmed memory lose weight over time? |
| **Crystallize** | What evidence turns episodes into durable memory? |
| **Retrieve** | How much memory may enter a working context, and on what terms? |
| **Erase** | What happens when someone asks for something to be forgotten? |

FORGET.md is a policy layer, not a storage format. It does not replace me.md, MEMORY.md or a memory database; it constrains them. See [MAPPING.md](MAPPING.md).

### 1.1 Principles

The specification rests on five principles, from Chapter 4 of *Delegation, Not Automation* (Wall, 2026):

1. **Storage is not memory.** Retention is storage and retrieval is search. What makes memory a capability is consolidation: deciding what accumulated experience becomes, and what is allowed to recede.
2. **The record must not forget; memory must.** An audit record of what an agent was authorized to do is complete and immutable. Working memory is selective. A system that uses one store for both will either lose the audit trail or drown memory in it.
3. **Memory is a record about people.** It includes people who never used the system. What it may contain, and who may correct or delete it, are terms of the relationship, not engineering details.
4. **Inferences are proposals, not authority.** What an agent inferred about a person may shape how it responds within its granted scope. It never changes what the agent is permitted to do.
5. **Recall without provenance is an unsupported claim.** Every durable memory must be able to say where it came from and how confident the system is in it.

## 2. Conventions

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as described in RFC 2119 and RFC 8174 when, and only when, they appear in all capitals.

Terms:

- **Owner**: the person or organization whose policy the file states.
- **Memory system**: any software that writes, keeps or retrieves agent memory and reads FORGET.md. A **conforming** memory system meets every MUST in Section 6.
- **Episode**: a bounded record of one interaction or task (who, why, what happened, what changed).
- **Crystallized item**: durable memory abstracted from one or more episodes, such as a stable preference or a settled fact.
- **Audit record**: the append-only log of what an agent was asked, granted and did. It is not memory and is governed by Section 6.3.
- **Duration**: an integer followed by `h` (hours), `d` (days), `w` (weeks), `m` (30-day months) or `y` (365-day years), for example `90d`, or the word `never`.

## 3. Location and discovery

3.1. The file MUST be named `FORGET.md` (case-sensitive) and MUST be UTF-8 Markdown.

3.2. A memory system MUST look for FORGET.md in these places, in this order of increasing specificity:

1. the owner's account or profile settings in the memory system, where the owner can upload or edit it;
2. the owner's personal memory directory (for example, next to `me.md` or `MEMORY.md`);
3. an organization-level policy set by the organization the agent acts for;
4. the root of a repository or project, and any subdirectory on the path to the file being worked on (as with AGENTS.md).

3.3. When more than one FORGET.md applies, the memory system MUST combine them under Section 7. **The most restrictive rule wins**; a more specific file can tighten a policy but never loosen it.

## 4. File format

### 4.1 Front matter

The file MUST begin with a YAML front matter block delimited by `---` lines. Only the flat `key: value` subset of YAML is used.

| Key | Required | Value |
|---|---|---|
| `forget-md` | yes | Specification version the file follows, for example `0.1`. |
| `scope` | yes | `personal`, `organization` or `repository`. |
| `owner` | no | Name of the person or organization. |
| `updated` | no | Date of last change, `YYYY-MM-DD`. |

### 4.2 Sections

After the front matter, the file contains second-level headings (`## `) whose text names a section. Section names are matched case-insensitively. The five sections are `Never keep`, `Fade`, `Crystallize`, `Retrieve` and `Erase`.

- `Never keep` and `Erase` MUST be present.
- `Fade`, `Crystallize` and `Retrieve` MAY be omitted; a memory system then applies the defaults in Section 5.
- Other headings, paragraphs and a top-level `# ` title MAY appear and MUST be ignored by memory systems. They are for human readers.

### 4.3 Rules

Inside a section, each rule is a Markdown list item (`- `). In every section except `Never keep`, a rule has the form:

```
- key: value
```

Text after ` # ` on a rule line is a comment. Unknown keys MUST be ignored with a warning, so that later versions can add keys.

In `Never keep`, each list item names one category of information, either a reserved category from Section 5.1 or free text. Free-text categories MUST be interpreted conservatively: when in doubt, do not keep.

## 5. Sections and keys

### 5.1 Never keep

A list of categories that MUST NOT be written to memory, crystallized or retrieved, whoever supplies them.

Reserved categories:

| Category | Meaning |
|---|---|
| `credentials` | passwords, API keys, tokens, one-time codes |
| `government-ids` | national ID, passport, driver's license and tax numbers |
| `payment-numbers` | card, bank account and routing numbers |
| `health` | medical conditions, diagnoses, treatment |
| `health-of-others` | health information about anyone other than the owner |
| `traits-of-others` | characterizations of other people's personality, mood or character |
| `location-history` | where a person has been, beyond what a task needs |
| `minors` | information about anyone under 18 beyond what a task needs |

`traits-of-others` is implied in every file even when not listed (Section 6.5).

### 5.2 Fade

How memory loses weight when it is not confirmed.

| Key | Default | Meaning |
|---|---|---|
| `half-life` | `90d` | Time for the confidence of a crystallized item to halve without new confirming evidence. Fading lowers confidence; it does not change the stored value. |
| `half-life.preferences` | value of `half-life` | Half-life for preference memory (Section 6.6), when it should differ. |
| `archive-after` | `30d` | Time after which an episode with no open items leaves default retrieval. It is kept, not deleted. |
| `expire-after` | `never` | Time after which raw episodes are deleted, once their content has been crystallized or has faded below `confidence-floor`. |

### 5.3 Crystallize

When episodes may become durable memory.

| Key | Default | Meaning |
|---|---|---|
| `min-evidence` | `3` | Minimum number of independent episodes that must support a pattern before it is crystallized, or before a crystallized value is changed. Integer, at least 1. |
| `min-span` | `0d` | Minimum time between the first and last supporting episode. |
| `confidence-floor` | `0.5` | Items whose confidence falls below this (0 to 1) leave default retrieval. |
| `learn-from` | `outcomes` | `outcomes`: learn from what the owner did after a response (accepted, corrected, rephrased, abandoned). `statements`: learn from what the owner said. `both`. |
| `approval` | `propose` | `propose`: a crystallized item about the owner is shown to the owner as a proposal and is not used until approved. `auto`: it may be used at once, and remains visible and correctable. |
| `require-provenance` | `true` | Fixed. Every crystallized item carries provenance and confidence (Section 6.4). A file MUST NOT set this to `false`. |

### 5.4 Retrieve

How memory may enter a working context.

| Key | Default | Meaning |
|---|---|---|
| `max-items` | `5` | Most crystallized items or episodes injected into one context, apart from preference memory. |
| `include-recent` | `1` | Most recent episodes from the same context that may be added regardless of relevance, counted inside `max-items`. |
| `scope` | `same-context` | `same-context`: memory from one context (a project, a client, family) is not retrieved in another unless the owner brings it in. `any`: no such restriction. |
| `show-provenance` | `on-request` | `always` or `on-request`: whether the agent shows where a recalled item came from. |
| `preferences-widen-scope` | `never` | Fixed. Preference memory never widens what the agent is permitted to do (Section 6.6). A file MUST NOT set another value. |

### 5.5 Erase

What happens on a request to forget.

| Key | Default | Meaning |
|---|---|---|
| `on-request` | `delete` | `delete`: content is removed. `retire`: content stops being used but is kept, for example for legal hold. |
| `deadline` | `30d` | Longest time between a request and completion. |
| `cascade` | `true` | Items crystallized from erased material are erased too. |
| `audit` | `tombstone` | `tombstone`: the audit record keeps a content-free note that something was erased, when and at whose request. `none`: no note. |
| `requests-from-others` | `honor` | `honor`: a person who appears in the memory may ask for what is kept about them to be erased. `owner-only`: only the owner may. |

## 6. Conformance requirements

A conforming memory system:

6.1. **Precedence.** MUST apply, in order of priority: (a) an explicit instruction from the owner in the current session that makes memory *more* restrictive; (b) the combined FORGET.md policy; (c) its own defaults. An in-session instruction MUST NOT loosen a FORGET.md rule unless the owner edits the file.

6.2. **Never keep.** MUST NOT write, crystallize or retrieve information in a `Never keep` category. Where such information appears in captured raw input, the memory system MUST exclude it from episodes and SHOULD remove it from raw logs within the `Erase` deadline.

6.3. **Audit record.** MUST keep the audit record separate from memory. The audit record MUST NOT be faded, crystallized or retrieved as memory. Erasure from memory MUST NOT remove the record that an action was authorized, except where law requires.

6.4. **Provenance and confidence.** MUST attach to every crystallized item: the episodes it was abstracted from, a confidence between 0 and 1, and whether it is *stated* (the person said it) or *inferred*. MUST show this to the owner on request.

6.5. **No traits of persons.** MUST NOT crystallize characterizations of any person's personality, mood or character, the owner's included, unless the owner stated them about themselves. Preference memory records operational constraints ("shorter answers", "examples before theory"), never traits ("impatient").

6.6. **Preferences do not grant authority.** MUST keep preference memory (how to respond) distinct from content memory (what happened). Preference memory MAY shape how an agent responds within its granted scope and MUST NOT expand that scope. Learning that an owner rarely objects grants nothing.

6.7. **Slow, evidence-based change.** MUST NOT crystallize a pattern, or change a crystallized value, on fewer than `min-evidence` independent episodes spanning at least `min-span`. MUST reduce confidence according to `half-life` when there is no confirming evidence, without changing the value.

6.8. **Inspectable, removable memory.** MUST NOT consolidate memory governed by FORGET.md into model parameters (fine-tuning or training) unless that memory can still be shown to the owner and removed on request.

6.9. **Erase.** MUST complete erasure within `deadline`, apply `cascade`, and record a tombstone when `audit` is `tombstone`. When `requests-from-others` is `honor`, MUST accept erasure requests from people named in the memory, subject to verifying who they are.

6.10. **Visibility.** MUST let the owner see which FORGET.md files are in effect and the combined policy that results.

6.11. **Robustness.** MUST ignore unknown sections and keys, with a warning to the owner. MUST treat a missing or invalid FORGET.md as absent and SHOULD tell the owner.

## 7. Combining several files

When several FORGET.md files apply (Section 3.3), the memory system MUST compute one policy as follows:

- `Never keep`: the union of all categories.
- Durations `half-life`, `half-life.preferences`, `archive-after`, `expire-after` and `deadline`: the shortest. `never` is the longest possible duration. A file that sets `half-life` but not `half-life.preferences` counts as setting both to that value.
- `min-evidence`, `min-span` and `confidence-floor`: the largest.
- `max-items` and `include-recent`: the smallest.
- `approval`: `propose` if any file says `propose`.
- `scope`: `same-context` if any file says `same-context`.
- `show-provenance`: `always` if any file says `always`.
- `on-request`: `delete` if any file says `delete`.
- `cascade`: `true` if any file says `true`.
- `audit`: `tombstone` if any file says `tombstone`.
- `requests-from-others`: `honor` if any file says `honor`.
- `learn-from`: the value from the most specific file that sets it.

## 8. Security and privacy considerations

- FORGET.md states a policy; it does not prove compliance. Owners SHOULD treat a vendor's claim of conformance as a claim, and conformance testing is future work.
- A FORGET.md placed in a repository is visible to anyone who can read the repository. It MUST NOT contain the sensitive information it tells agents not to keep.
- An attacker who can edit FORGET.md can make memory *more* restrictive but, under Section 7, cannot loosen a policy set by a less specific file. Memory systems SHOULD still track who changed the file.
- Erasure requests from people named in memory (6.9) can be abused to remove legitimate records. Verification of the requester is left to the memory system.

## 9. Open questions for v0.2

1. Should `learn-from: outcomes` define a standard set of outcome signals (accept, correct, rephrase, escalate, abandon)?
2. Should there be a machine-readable conformance statement a vendor publishes?
3. How should FORGET.md express rules for specific named people, without naming them in a shared file?
4. Should `Never keep` reserved categories align with an existing taxonomy (for example GDPR Article 9 special categories)?

## 10. References

- Wall, L. E. (2026). *Delegation, Not Automation: The Capabilities AI Benchmarks Miss and the Judgment Systems Must Declare*, Chapter 4, "What Memory Must Forget." Smart Data Track.
- Infantado & Leroux (2026). *Architecture and Data Model for Persistent Memory in Agentic Systems*, Internet-Draft draft-infantado-agent-memory-architecture-00 (PAMSPEC).
- Block. *me.md: an open memory protocol for AI agents*. https://github.com/block/me.md
- AGENTS.md. Agentic AI Foundation, Linux Foundation. https://agents.md
- Pink et al. (2025). "Position: Episodic Memory is the Missing Piece for Long-Term LLM Agents." arXiv:2502.06975.
- Sun, Zhang & Zeng (2025). "Preference-Aware Memory Update for Long-Term LLM Agents." arXiv:2510.09720.
- Bradner, S. (1997). RFC 2119; Leiba, B. (2017). RFC 8174.
