# Skills Optimizer

A meta-skill and CLI linter that restructures large, evolving Agent Skills for **optimal gradual discovery**, **minimal context usage**, **proactive pitfall avoidance**, and **informed decision-making**—without sacrificing technical depth.

![Skills Optimizer — 3-Tier Gradual Discovery Architecture](assets/architecture-dag.jpg)

---

## Why This Exists (The Problem with Growing Skills)

Agent Skills that accumulate real-world lessons across multiple projects tend to degrade in four predictable ways:

1. **Context bloat & silent truncation:** Monolithic reference files (`40–90 KB+`) blow past single-read byte limits, forcing pagination and burning tens of thousands of tokens on irrelevant domains (e.g., loading underwater optics and snow shaders while building a desert mecha game).
2. **Pitfalls discovered *after* the mistake:** Lessons buried at the bottom of a 40 KB file or linked only in a late "Optimization" phase are read only *after* the agent already wrote buggy code.
3. **Passive or misleading recommendations:** Without a structured Plan-Time Skill Sweep and clear `validated` vs. `proposed` status labels, agents either wait for the user to suggest techniques already in the skill, or recommend unbenchmarked / wrong-backend recipes as proven defaults.
4. **Silent drift & helper rot:** Over time, refactors leave behind broken `#fragment` anchors, outdated library version pins (causing agents to scaffold obsolete dependencies), hardcoded local paths, unescaped Markdown table pipes, and helper scripts that contradict the skill's own lessons.

---

## What `skills-optimizer` Accomplishes

When you invoke `skills-optimizer` on any skill directory, it guides the agent through a disciplined, approval-gated 6-phase transformation:

```text
Phase 1: Quantitative & Structural Audit  (scripts/audit_skill.py + manual inspection)
   │
   ▼
Phase 2: Redesign Proposal & User Approval Gate  (never edits before approval!)
   │
   ▼
Phase 3: 3-Tier Gradual Discovery Refactor  (100% verbatim technical preservation)
   │      ├── Tier 0: Lean SKILL.md router (Deliverable + Archetype + Pre-Flight Gotchas)
   │      ├── Tier 1: Compact INDEX.md routers (exact L<start>–L<end> line spans + status/backend tags)
   │      └── Tier 2: Focused leaf modules (≤ 32 KB each, zero truncation) + hardened helpers/templates
   ▼
Phase 4: Automated Linting & Helper Verification  (0 link / #anchor / TOC / table / stale-string errors)
   │
   ▼
Phase 5: Adversarial Review & Closure  (single-model or multi-model cross-check)
   │
   ▼
Phase 6: Final Re-Lint & Measured Before/After Report
```

### Key Outcomes for Any Target Skill

- **60–90% lower context cost per task:** Agents open a lean `SKILL.md`, scan compact `INDEX.md` files (`1–9 KB`) once during planning, and jump directly to exact `L<start>–L<end>` slices or small leaf files (`4–25 KB`).
- **Proactive pitfall prevention:** High-cost cross-project traps are surfaced on Turn 1 as concise Pre-Flight Gotchas, wired directly into the exact development phase *before* code is written, and organized in a dual **Pre-Flight (`Read BEFORE doing X`) + Symptom Triage (`Read WHEN you see Y`)** index.
- **Informed, opinionated planning:** Agents proactively fold the skill's live-validated defaults into the project plan as `(Recommended)`, clearly separate `validated` defaults from `proposed` research candidates (with backend/platform tags), and re-check the skill indexes whenever a new problem appears mid-build.
- **Model-agnostic by design:** Every structural improvement (compact router, standard Markdown indexes, `L<start>–L<end>` spans, explicit status/compatibility tags, self-contained scripts) works equally well across **any** LLM, context window size, or agent harness—never tied to one vendor or model family.
- **Code & doc parity:** Shipped helper scripts and starter templates are audited against the skill's own lessons so tools never reproduce the pitfalls the docs warn against.
- **Optional multi-model adversarial review:** Phase 5 runs an independent review pass with your active model by default; if you happen to have access to additional models/CLIs, the skill suggests an optional multi-model cross-check because different model families routinely catch complementary blind spots (e.g., evaluator code bugs vs. misfiled lessons and policy drift). Not required if you only use one model.
- **Permanent regression guard:** Ships a reusable `scripts/audit_skill.py` linter that checks file sizes, links, GitHub `#fragment` anchors, TOC `L<start>–L<end>` boundaries, inline line-slice citations, Markdown table column counts, banned stale strings, and stray `__pycache__` artifacts.

---

## Proven Real-World Benchmark

This workflow was developed and battle-tested on a `510 KB` (`~127.5k`-token) production 3D scene skill and audited independently across multiple frontier model families:

| Metric | Before Optimization | After Optimization |
|---|---|---|
| **Turn-1 `SKILL.md` load** | `27.1 KB` (`~6.8k` tok) | **`17.5 KB` (`~4.4k` tok)** *(incl. Turn-1 gotchas + dual routers)* |
| **Phase 0 Kickoff read set** | `184 KB` (`~46k` tok, 2 truncations) | **`~30 KB` (`~7.5k` tok)** *(−84%)* |
| **Single recipe lookup** | `136 KB` (truncated!) | **`~9–11 KB`** *(INDEX + exact line slice, −92%)* |
| **Files exceeding `46 KB` read limit** | `2` (`90 KB`, `46.3 KB`) | **`0`** *(all 38 Markdown files `≤ 30 KB`)* |
| **Technical recipes preserved** | `69` | **`69 / 69` (`100%` verbatim)** |
| **Adversarial audit result** | `NEEDS REVISION` (misfiled lessons, broken anchors, `0/0` bug) | **`PASS` (`0 CRITICAL / 0 MAJOR / 0 linter errors`)** |

---

## How to Use

### With Your Agent
Ask your agent to activate `skills-optimizer` on a skill path:
- *"Use `skills-optimizer` to audit and optimize `/path/to/my-skill` for gradual discovery and pitfall avoidance. Propose a plan before editing."*
- *"Run `skills-optimizer` on this workspace's `.agents/skills/deploy-runbook/` and add an automated linter."*

### Standalone CLI Auditor
Run the bundled linter directly on any skill directory:

```bash
python3 ~/.agents/skills/skills-optimizer/scripts/audit_skill.py /path/to/my-skill
```

Optional flags:
- `--max-kb 32` — warn (or fail with `--strict-size`) if any agent Markdown file (`SKILL.md`, `references/`, `templates/`) exceeds `N` KB (default: `32`; `> 46 KB` is always a hard truncation error)
- `--max-lines 750` — warn (or fail with `--strict-size`) if any agent Markdown file exceeds `N` lines (default: `750`; `> 800 lines` is always a hard truncation error)
- `--ban "REGEX::reason"` — add custom domain-specific banned stale strings (repeatable)
- `--allow-pattern "REGEX"` — exempt specific matches from `--ban` checks (repeatable)
- `--json` — emit machine-readable audit metrics for before/after comparisons
