---
name: skills-optimizer
description: >-
  Audit, modularize, and harden Agent Skills for minimal context usage, gradual discovery,
  proactive pitfall avoidance, and informed decision-making without losing technical depth.
  Use when the user asks to review, shrink, split, reorganize, lint, or optimize an existing
  skill (or check whether agents reliably follow a skill's defaults and lessons).
---

# Skills Optimizer

Turn large, monolithic, or drift-prone Agent Skills into lean **3-tier gradual-discovery**
packages that consume minimal context, surface costly pitfalls *before* coding, guide
agents toward live-validated defaults, and stay clean via automated linting.

**Gradual-discovery rule (self-applied):** Load only the reference doc for the active phase
below (`4–7 KB` each). Never modify the target skill until the user approves the Phase 2
redesign proposal.

---

## Core Objectives (What "Optimized" Means)

1. **Minimal Context & Optimal Gradual Discovery:** Lean `SKILL.md` router (`≤ 18 KB`; keep
   naturally compact `4–8 KB` skills compact), compact `INDEX.md` files (`1–10 KB`) with
   exact `L<start>–L<end>` spans, and focused leaf modules (`≤ 32 KB` / `≤ 750 lines`,
   never exceeding `46 KB` / `800 lines` single-read limits).
2. **Proactive Pitfall Avoidance:** High-cost silent traps surface *before* implementation
   via Turn-1 Pre-Flight Gotchas, step-wired `lessons/` slices, a dual Pre-Flight + Symptom
   Triage index, and shipped scripts/templates that embody the lessons.
3. **Informed, Opinionated Decision-Making:** Deliverable/mode-first + archetype routing,
   a lightweight Plan-Time Skill Sweep that leads with `(Recommended)` **validated**
   defaults, explicit `validated` vs. `proposed` + compatibility tagging, a structured brief
   / plan slot capturing strategy + pitfalls, and a Mid-Task Skill Re-Check rule.
4. **Model-Agnostic Portability & Automated Hygiene:** Optimize for **any** LLM or agent
   harness (never tune around quirks of one specific model or provider), preserve 100% of
   recipes, equations, and hard-won lessons unless the user approves pruning, strip personal
   paths / stale library pins / project-specific leaks, and enforce integrity with an
   automated linter (`0` broken links, `#anchors`, TOC ranges, or table column breaks).

---

## Deliverable Router (Pick Only the Phases Needed)

| User Request | Phases to Run |
|---|---|
| **Lint / Audit only** *(read-only health check)* | **Phase 1 only** — run `audit_skill.py` + `audit-checklist.md` and report findings. |
| **Adversarial Review only** *(read-only critique)* | **Phase 1 + Phase 5** — quantitative baseline + adversarial review report (`0` edits). |
| **Full Optimization / Modularization** | **Phases 1 → 6** (stop at Phase 2 for explicit user approval before editing). |

---

## 6-Phase Optimization Workflow

**Optional deterministic helper:** when `python3` and shell access are available, run
`python3 ~/.agents/skills/skills-optimizer/scripts/audit_skill.py <target_skill_dir>` for
instant zero-token size/link/anchor/TOC/table checks. In no-shell or restricted harnesses,
fall back cleanly to search/grep + manual inspection via [audit-checklist.md](references/audit-checklist.md).

| # | Phase | Gate / Output | Read / Run |
|---|---|---|---|
| **1** | **Quantitative & Structural Audit** | Measured size/token table, bloat hotspots, broken links/anchors, stale leaks, routing & helper gaps | Run `audit_skill.py <target_skill_dir>`, read [audit-checklist.md](references/audit-checklist.md) |
| **2** | **Redesign Proposal (Approval Gate)** | Proposed 3-tier file map, before/after context savings, policy choices (100% preservation vs. pruning, opt-in monoliths) — **wait for user approval** | [gradual-discovery-patterns.md](references/gradual-discovery-patterns.md) |
| **3** | **Modular Refactor & Decision Loop** | Verbatim H2/H3 splits, auto-generated `L<start>–L<end>` `INDEX.md` files, re-filed `lessons/`, `validated` vs. `proposed` split, lean `SKILL.md`, helper script parity | [gradual-discovery-patterns.md](references/gradual-discovery-patterns.md) |
| **4** | **Automated Linting & Unit Checks** | `0` errors from `audit_skill.py` (and optional skill-local `scripts/check_skill.py`), syntax/edge-case tests on helper scripts, stray `.pyc`/`.DS_Store` removed | Run `audit_skill.py <target_skill_dir>` |
| **5** | **Adversarial Review & Closure** | Independent audit against all 4 objectives — runs with the active model by default; **optionally suggest a multi-model cross-check** if the user has access to other models. Fix all `CRITICAL`/`MAJOR` + approved `MINOR` items | [adversarial-review-playbook.md](references/adversarial-review-playbook.md) |
| **6** | **Final Verification & Summary** | Clean re-lint (`0` errors) + concrete before/after metrics table | Run `audit_skill.py <target_skill_dir>` |

---

## Pre-Flight Gotchas When Optimizing Skills

Avoid these refactoring failures caught in real adversarial skill audits:

- **Splitting files breaks `#fragment` anchors:** Path-only link checkers miss links like
  `INDEX.md#section` where the file exists but the heading moved to a leaf file; always
  validate `#fragment` slugs against exact destination headings
  ([gradual-discovery-patterns.md](references/gradual-discovery-patterns.md#2-verbatim-splitting-protocol-zero-technical-loss)).
- **Turn-1 gotchas & symptom tables drift from leaf files:** Verify every summarized pitfall
  actually exists in its linked module and matches its true scope—never frame an
  experimental-tool workaround as a default rule
  ([gradual-discovery-patterns.md](references/gradual-discovery-patterns.md#3-proactive-pitfall-wiring)).
- **Conflating `proposed` ideas with `validated` defaults:** Separate battle-tested defaults
  from unbenchmarked or platform-specific options with explicit status and compatibility
  tags ([gradual-discovery-patterns.md](references/gradual-discovery-patterns.md#4-informed-decision-making-loop)).
- **Shipped scripts contradicting documented lessons:** Always audit `scripts/` and
  `templates/` alongside docs (silent `|| true` error swallowing, stale library versions,
  manifest builders clobbering manual flags, or `0/0` evaluators returning green `1.0`)
  ([audit-checklist.md](references/audit-checklist.md#2-manual-structural--behavioral-audit)).
- **Inline `L<start>–L<end>` slices silently rotting:** Validate both `L<start>` AND
  `L<end>` bounds across TOCs and inline file citations (`audit_skill.py` checks both, with
  or without inner backticks)
  ([audit-checklist.md](references/audit-checklist.md#1-run-the-automated-baseline-auditor-optional-when-python3--shell-are-available)).
- **Unescaped `|` in Markdown tables & stray bytecode/OS clutter:** Escape pipes inside
  table cells (`\|`) and delete `__pycache__/`, `*.pyc`, and `.DS_Store` artifacts
  ([gradual-discovery-patterns.md](references/gradual-discovery-patterns.md#5-model-agnostic-hygiene-portability--helper-parity)).

---

## Files in This Skill

- [README.md](README.md) — Human-facing overview of what this skill accomplishes, its
  3-tier architecture, real before/after benchmarks, and standalone CLI usage.
- [references/audit-checklist.md](references/audit-checklist.md) — Phase 1 audit protocol
  (byte/token profiling, monolith detection, routing & leak checks, helper parity).
- [references/gradual-discovery-patterns.md](references/gradual-discovery-patterns.md) —
  Phase 2–3 blueprint (3-tier router/index/leaf layout, verbatim Python splitting,
  pre-flight pitfall wiring, `validated` vs. `proposed` separation, Mid-Task Re-Check).
- [references/adversarial-review-playbook.md](references/adversarial-review-playbook.md) —
  Phase 5 single- and optional multi-model adversarial review prompt, severity rubric, and
  closure checklist.
- [scripts/audit_skill.py](scripts/audit_skill.py) — Optional stdlib-only CLI auditor and
  linter for any Agent Skill directory (use when `python3` + shell access are available).
