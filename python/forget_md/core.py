"""Parse, validate and combine FORGET.md files.

Implements Sections 4, 5 and 7 of the FORGET.md specification v0.1.
Standard library only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SPEC_VERSION = "0.1"

SECTIONS = ("never keep", "fade", "crystallize", "retrieve", "erase")
REQUIRED_SECTIONS = ("never keep", "erase")
SCOPES = ("personal", "organization", "repository")

RESERVED_CATEGORIES = (
    "credentials",
    "government-ids",
    "payment-numbers",
    "health",
    "health-of-others",
    "traits-of-others",
    "location-history",
    "minors",
)

# Key schema per section: key -> (kind, allowed values or None)
# kinds: duration, int, float, enum, fixed
SCHEMA: Dict[str, Dict[str, Tuple[str, Optional[Tuple[str, ...]]]]] = {
    "fade": {
        "half-life": ("duration", None),
        "half-life.preferences": ("duration", None),
        "archive-after": ("duration", None),
        "expire-after": ("duration", None),
    },
    "crystallize": {
        "min-evidence": ("int", None),
        "min-span": ("duration", None),
        "confidence-floor": ("float", None),
        "learn-from": ("enum", ("outcomes", "statements", "both")),
        "approval": ("enum", ("propose", "auto")),
        "require-provenance": ("fixed", ("true",)),
    },
    "retrieve": {
        "max-items": ("int", None),
        "include-recent": ("int", None),
        "scope": ("enum", ("same-context", "any")),
        "show-provenance": ("enum", ("always", "on-request")),
        "preferences-widen-scope": ("fixed", ("never",)),
    },
    "erase": {
        "on-request": ("enum", ("delete", "retire")),
        "deadline": ("duration", None),
        "cascade": ("enum", ("true", "false")),
        "audit": ("enum", ("tombstone", "none")),
        "requests-from-others": ("enum", ("honor", "owner-only")),
    },
}

DEFAULTS: Dict[str, str] = {
    "half-life": "90d",
    "archive-after": "30d",
    "expire-after": "never",
    "min-evidence": "3",
    "min-span": "0d",
    "confidence-floor": "0.5",
    "learn-from": "outcomes",
    "approval": "propose",
    "require-provenance": "true",
    "max-items": "5",
    "include-recent": "1",
    "scope": "same-context",
    "show-provenance": "on-request",
    "preferences-widen-scope": "never",
    "on-request": "delete",
    "deadline": "30d",
    "cascade": "true",
    "audit": "tombstone",
    "requests-from-others": "honor",
}

DURATION_RE = re.compile(r"^(\d+)([hdwmy])$")
HOURS = {"h": 1, "d": 24, "w": 24 * 7, "m": 24 * 30, "y": 24 * 365}
NEVER = float("inf")


def duration_hours(value: str) -> float:
    """Return a duration in hours; `never` is infinite. Raises ValueError."""
    if value == "never":
        return NEVER
    m = DURATION_RE.match(value)
    if not m:
        raise ValueError(f"not a duration: {value!r}")
    return int(m.group(1)) * HOURS[m.group(2)]


@dataclass
class Issue:
    level: str  # "error" or "warning"
    line: int
    message: str

    def __str__(self) -> str:
        where = f"line {self.line}" if self.line else "file"
        return f"{self.level}: {where}: {self.message}"


@dataclass
class Policy:
    meta: Dict[str, str] = field(default_factory=dict)
    never_keep: List[str] = field(default_factory=list)
    rules: Dict[str, str] = field(default_factory=dict)
    sections: List[str] = field(default_factory=list)
    source: str = ""
    # positions for error reporting
    rule_lines: Dict[str, int] = field(default_factory=dict)
    section_of: Dict[str, str] = field(default_factory=dict)


def _strip_comment(text: str) -> str:
    idx = text.find(" # ")
    if idx < 0 and text.endswith(" #"):
        idx = len(text) - 2
    return (text[:idx] if idx >= 0 else text).strip()


def parse(text: str, source: str = "") -> Tuple[Policy, List[Issue]]:
    """Parse FORGET.md text. Returns the policy and syntax-level issues."""
    policy = Policy(source=source)
    issues: List[Issue] = []
    lines = text.splitlines()

    i = 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i >= len(lines) or lines[i].strip() != "---":
        issues.append(Issue("error", i + 1 if i < len(lines) else 0,
                            "file must begin with a '---' front matter block"))
        body_start = i
    else:
        j = i + 1
        while j < len(lines) and lines[j].strip() != "---":
            raw = lines[j].strip()
            if raw and not raw.startswith("#"):
                if ":" not in raw:
                    issues.append(Issue("error", j + 1, f"front matter line is not 'key: value': {raw!r}"))
                else:
                    k, v = raw.split(":", 1)
                    policy.meta[k.strip().lower()] = v.strip().strip("'\"")
            j += 1
        if j >= len(lines):
            issues.append(Issue("error", i + 1, "front matter block is not closed with '---'"))
            body_start = j
        else:
            body_start = j + 1

    current: Optional[str] = None
    for n in range(body_start, len(lines)):
        line = lines[n]
        stripped = line.strip()
        if stripped.startswith("## "):
            name = stripped[3:].strip().lower()
            if name in SECTIONS:
                current = name
                if name in policy.sections:
                    issues.append(Issue("error", n + 1, f"section '{stripped[3:].strip()}' appears twice"))
                else:
                    policy.sections.append(name)
            else:
                current = None
                issues.append(Issue("warning", n + 1, f"unknown section '{stripped[3:].strip()}' is ignored"))
            continue
        if stripped.startswith("# ") or stripped.startswith("### "):
            # titles and sub-headings are for humans; a new H1 ends the section
            if stripped.startswith("# "):
                current = None
            continue
        if current is None or not stripped.startswith(("- ", "* ")):
            continue
        item = _strip_comment(stripped[2:])
        if not item:
            continue
        if current == "never keep":
            policy.never_keep.append(item)
            continue
        if ":" not in item:
            issues.append(Issue("error", n + 1, f"rule must be 'key: value', got {item!r}"))
            continue
        k, v = item.split(":", 1)
        k, v = k.strip().lower(), v.strip().lower()
        if k in policy.rules:
            issues.append(Issue("error", n + 1, f"key '{k}' is set twice"))
            continue
        policy.rules[k] = v
        policy.rule_lines[k] = n + 1
        policy.section_of[k] = current
    return policy, issues


def validate(policy: Policy) -> List[Issue]:
    """Check a parsed policy against Sections 4 and 5."""
    issues: List[Issue] = []
    meta = policy.meta

    version = meta.get("forget-md")
    if not version:
        issues.append(Issue("error", 0, "front matter must set 'forget-md' (specification version)"))
    elif version != SPEC_VERSION:
        issues.append(Issue("warning", 0, f"file declares version {version}; this validator implements {SPEC_VERSION}"))

    scope = meta.get("scope")
    if not scope:
        issues.append(Issue("error", 0, "front matter must set 'scope'"))
    elif scope not in SCOPES:
        issues.append(Issue("error", 0, f"scope must be one of {', '.join(SCOPES)}; got {scope!r}"))

    updated = meta.get("updated")
    if updated and not re.match(r"^\d{4}-\d{2}-\d{2}$", updated):
        issues.append(Issue("warning", 0, f"'updated' should be YYYY-MM-DD; got {updated!r}"))

    for sec in REQUIRED_SECTIONS:
        if sec not in policy.sections:
            title = sec.capitalize()
            issues.append(Issue("error", 0, f"required section '## {title}' is missing"))

    for key, value in policy.rules.items():
        line = policy.rule_lines.get(key, 0)
        sec = policy.section_of.get(key, "")
        spec = SCHEMA.get(sec, {}).get(key)
        if spec is None:
            home = next((s for s, keys in SCHEMA.items() if key in keys), None)
            if home:
                issues.append(Issue("error", line, f"key '{key}' belongs in '## {home.capitalize()}', not '## {sec.capitalize()}'"))
            else:
                issues.append(Issue("warning", line, f"unknown key '{key}' is ignored"))
            continue
        kind, allowed = spec
        if kind == "duration":
            try:
                duration_hours(value)
            except ValueError:
                issues.append(Issue("error", line, f"'{key}' must be a duration like 90d or 'never'; got {value!r}"))
        elif kind == "int":
            if not value.isdigit():
                issues.append(Issue("error", line, f"'{key}' must be a whole number; got {value!r}"))
            elif key == "min-evidence" and int(value) < 1:
                issues.append(Issue("error", line, "'min-evidence' must be at least 1"))
        elif kind == "float":
            try:
                f = float(value)
                if not 0 <= f <= 1:
                    raise ValueError
            except ValueError:
                issues.append(Issue("error", line, f"'{key}' must be a number from 0 to 1; got {value!r}"))
        elif kind == "enum":
            if value not in allowed:
                issues.append(Issue("error", line, f"'{key}' must be one of {', '.join(allowed)}; got {value!r}"))
        elif kind == "fixed":
            if value not in allowed:
                issues.append(Issue("error", line, f"'{key}' is fixed by the specification and must be '{allowed[0]}'; got {value!r}"))

    ir, mi = policy.rules.get("include-recent"), policy.rules.get("max-items")
    if ir and mi and ir.isdigit() and mi.isdigit() and int(ir) > int(mi):
        issues.append(Issue("error", policy.rule_lines.get("include-recent", 0),
                            "'include-recent' cannot exceed 'max-items'"))

    if "never keep" in policy.sections and not policy.never_keep:
        issues.append(Issue("warning", 0, "'## Never keep' lists no categories; traits-of-others still applies"))
    return issues


def load(path: str) -> Tuple[Policy, List[Issue]]:
    """Read, parse and validate one file."""
    text = Path(path).read_text(encoding="utf-8")
    policy, issues = parse(text, source=str(path))
    issues += validate(policy)
    issues.sort(key=lambda x: (x.line, x.level))
    return policy, issues


def effective(policy: Policy) -> Dict[str, object]:
    """The complete policy one file implies, with defaults filled in (Section 5)."""
    rules = dict(DEFAULTS)
    rules.setdefault("half-life.preferences", None)
    rules.update(policy.rules)
    if rules.get("half-life.preferences") is None:
        rules["half-life.preferences"] = rules["half-life"]
    never_keep = list(dict.fromkeys(policy.never_keep + ["traits-of-others"]))
    return {"never-keep": never_keep, **rules}


_SHORTEST = ("half-life", "half-life.preferences", "archive-after", "expire-after", "deadline")
_LARGEST_INT = ("min-evidence",)
_LARGEST_DUR = ("min-span",)
_LARGEST_FLOAT = ("confidence-floor",)
_SMALLEST_INT = ("max-items", "include-recent")
_PREFER = {
    "approval": "propose",
    "scope": "same-context",
    "show-provenance": "always",
    "on-request": "delete",
    "cascade": "true",
    "audit": "tombstone",
    "requests-from-others": "honor",
}


def merge(policies: List[Policy]) -> Dict[str, object]:
    """Combine policies ordered from least to most specific (Section 7)."""
    if not policies:
        return effective(Policy())
    # Defaults count only where no file sets a key, so merge explicit values.
    explicit: List[Dict[str, str]] = [p.rules for p in policies]
    result = effective(Policy())
    never: List[str] = []
    for p in policies:
        never += p.never_keep
    result["never-keep"] = list(dict.fromkeys(never + ["traits-of-others"]))

    def values(key: str) -> List[str]:
        if key == "half-life.preferences":
            # a file that sets only half-life implies the same for preferences
            return [r.get(key) or r["half-life"] for r in explicit if key in r or "half-life" in r]
        return [r[key] for r in explicit if key in r]

    for key in _SHORTEST:
        vs = values(key)
        if vs:
            result[key] = min(vs, key=duration_hours)
    for key in _LARGEST_INT:
        vs = values(key)
        if vs:
            result[key] = str(max(int(v) for v in vs))
    for key in _LARGEST_DUR:
        vs = values(key)
        if vs:
            result[key] = max(vs, key=duration_hours)
    for key in _LARGEST_FLOAT:
        vs = values(key)
        if vs:
            result[key] = max(vs, key=float)
    for key in _SMALLEST_INT:
        vs = values(key)
        if vs:
            result[key] = str(min(int(v) for v in vs))
    for key, strict in _PREFER.items():
        vs = values(key)
        if vs:
            result[key] = strict if strict in vs else vs[-1]
    vs = values("learn-from")
    if vs:
        result["learn-from"] = vs[-1]
    if not values("half-life.preferences"):
        result["half-life.preferences"] = result["half-life"]
    if int(result["include-recent"]) > int(result["max-items"]):
        result["include-recent"] = result["max-items"]
    return result
