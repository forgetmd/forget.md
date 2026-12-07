# FORGET.md

**An open file that sets how AI agents must forget.** · [forgetmd.org](https://forgetmd.org)

AI agents now remember you across sessions. Files like AGENTS.md, CLAUDE.md, MEMORY.md and me.md tell agents what to know. None of them lets you say what an agent must *never keep*, how fast unconfirmed memory should *fade*, when experience may *crystallize* into durable memory, how much may be *retrieved*, or what happens when you ask it to *erase*.

FORGET.md is that file. You write it once, in plain Markdown, and every memory system that reads it must follow it.

```markdown
---
forget-md: 0.1
scope: personal
---

## Never keep
- credentials
- health-of-others
- traits-of-others

## Fade
- half-life: 90d          # unconfirmed memory loses half its confidence every 90 days

## Crystallize
- min-evidence: 3         # a pattern needs 3 separate episodes before it becomes memory
- learn-from: outcomes    # learn from what I did next, not just what I said
- approval: propose       # show me before using it

## Retrieve
- max-items: 5
- scope: same-context     # work memory stays out of family conversations

## Erase
- on-request: delete
- deadline: 7d
- cascade: true           # anything derived from it goes too
```

## Why a file about forgetting?

- **Storage is not memory.** Keeping everything isn't remembering well. Good memory decides what experience becomes and what is allowed to recede.
- **The record must not forget; memory must.** The audit trail of what an agent was authorized to do stays complete. Working memory stays selective.
- **Memory is about people,** including people who never used the system. FORGET.md bars agents from recording their traits and lets them ask for erasure.
- **Inferences aren't permissions.** An agent that learned you rarely object has learned nothing about what it's allowed to do.

## What's here

| Path | What it is |
|---|---|
| [SPEC.md](SPEC.md) | The specification, v0.1 draft |
| [MAPPING.md](MAPPING.md) | How FORGET.md maps onto the IETF PAMSPEC draft and Block's me.md |
| [examples/](examples/) | Personal, organization and repository examples |
| [python/](python/) | Reference validator and merger, standard library only (`pip install forget-md`) |
| [js/](js/) | The same in JavaScript, no dependencies (`npm install forget-md`) |
| [GOVERNANCE.md](GOVERNANCE.md) | How the spec changes, and its neutrality |
| [IMPLEMENTATIONS.md](IMPLEMENTATIONS.md) | Who supports FORGET.md |

## Install and validate

```bash
pip install forget-md        # Python 3.9+, no dependencies
npm install -g forget-md     # Node 18+, no dependencies (or run it with npx forget-md)
```

Both install the same command:

```bash
forget-md validate FORGET.md
forget-md merge company/FORGET.md project/FORGET.md
```

`merge` combines files from least to most specific. The most restrictive rule always wins, so a project file can tighten a company policy but never loosen it.

## Relation to other work

FORGET.md is a policy layer, not a memory store. It's designed to sit on top of:

- **[AGENTS.md](https://agents.md)**: instructions for coding agents. FORGET.md sits next to it in a repository.
- **[me.md](https://github.com/block/me.md)** (Block): a person-owned memory file. FORGET.md sets the forgetting rules for it.
- **PAMSPEC** (IETF draft `draft-infantado-agent-memory-architecture-00`): storage, lifecycle and provenance. FORGET.md says *when* its lifecycle transitions happen.

## Origin

FORGET.md comes from Chapter 4, "What Memory Must Forget," of *Delegation, Not Automation* (Lucas E. Wall, 2026).

## Status and contributing

This is a **v0.1 draft for public comment**. The open questions are listed in [SPEC.md §9](SPEC.md#9-open-questions-for-v02). Issues and pull requests are welcome, especially from people building memory systems.

## License

Code: Apache-2.0 ([LICENSE](LICENSE)). Specification text: CC BY 4.0 ([LICENSE-SPEC.md](LICENSE-SPEC.md)).
