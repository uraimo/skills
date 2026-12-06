# Phase 2–3 — 3-Tier Gradual Discovery & Decision-Loop Blueprint

Apply these patterns only after the user approves the Phase 2 proposal. Adapt the module
names and routing axes to the target skill's actual domain (review/audit, refactoring,
DevOps/CLI runbook, tutoring/research, or project-building).

---

## 1. The 3-Tier Architecture

```text
Tier 0: SKILL.md (target ≤ 18 KB; naturally small 4–8 KB skills should stay small!)
  ├── Core principles (lead with validated defaults; label proposed/experimental clearly)
  ├── High-Cost Pre-Flight Gotchas (6–10 concise Turn-1 tripwires, each linked to its backing doc)
  ├── Step 1: Deliverable / Task-Mode Router (e.g. audit-only | plan-only | build | migrate | extend)
  ├── Step 2: Domain / Archetype Fast-Path Router (maps topic -> exact leaf files or L-slices)
  ├── Phase / Step Table (each step wires its exact pre-flight pitfalls slice!)
  ├── Entry Checklist + Plan-Time Skill Sweep (when planning multi-step work)
  ├── Working Rules (including Mid-Task Skill Re-Check across the skill's indexes)
  └── Compact File Map + Linter Command

Tier 1: Compact Discovery Indexes (1–10 KB each, 1-shot readable)
  ├── references/<strategies-or-defaults>.md  (live-validated defaults with exact line TOC)
  ├── references/<domain-pack>/INDEX.md       (1-line-per-topic with exact L<start>–L<end> spans)
  └── references/lessons/INDEX.md             (Pre-Flight "Read BEFORE" + Symptom "Read WHEN" + L spans)

Tier 2: Focused Leaf Modules (≤ 32 KB / ≤ 750 lines each; never > 46 KB / 800 lines)
  ├── references/<domain-pack>/<leaf>.md      (status banner + compatibility tags where applicable)
  ├── references/lessons/<domain>.md          (pitfalls strictly filed under their true subsystem)
  └── Large strictly-opt-in references kept single-file with a line TOC when rarely loaded
```

---

## 2. Verbatim Splitting Protocol (Zero Technical Loss)

When the user chooses **100% preservation**:
1. **Split programmatically on exact `##` / `###` boundaries using Python**, never by
   manually summarizing large technical docs in prose (manual rewrites silently drop
   equations, flags, constants, and edge cases).
2. **Assert 100% section/item accounting** in the split script (`assert len(copied) == len(orig)`).
3. **Rewrite relative links cleanly** when moving files into subdirectories (`foo.md` →
   `../foo.md`), and point every `#fragment` anchor to the exact **leaf file** where the
   heading now lives — never leave `#fragment` pointing at an `INDEX.md`.
4. **Auto-generate `L<start>–L<end>` spans** in every `INDEX.md` and self-TOC directly from
   the written files, and verify both `L<start>` AND `L<end>` with `audit_skill.py`.

---

## 3. Proactive Pitfall Wiring

Making pitfalls cheap to search is **not** enough — wire them into the agent's workflow
*before* mistakes happen:

1. **Re-file misplaced lessons first:** Group pitfalls strictly by the subsystem where an
   agent encounters them (e.g., move shader/reflection pitfalls out of terrain into
   materials; move auth pitfalls out of general setup into auth; move CI pitfalls out of
   testing into deployment).
2. **Add `###` subheadings** inside mixed modules so `lessons/INDEX.md` offers `1–5 KB`
   pre-flight slices instead of forcing an entire `12–17 KB` file.
3. **Wire exact `lessons/` slices into every relevant phase/step** in `SKILL.md` (not only
   a late debugging/optimization step), checking that no high-frequency trap falls outside
   its phase's line slice.
4. **Verify every Turn-1 gotcha:** Every bullet in `SKILL.md`'s `High-Cost Pre-Flight
   Gotchas` must link to a file that actually contains the detailed lesson and matches its
   real scope (never present an optional/experimental tool's workaround as a default rule).

---

## 4. Informed Decision-Making Loop

Ensure any agent using the skill proactively applies its best defaults and never promotes
unvalidated or incompatible ideas:

1. **Separate `validated` defaults from `proposed` / experimental options + tag compatibility:**
   - Live-validated techniques supply `(Recommended)` defaults (`Status: validated`).
   - Unbenchmarked or experimental options carry an explicit `Status: proposed` banner and
     per-item compatibility tags (e.g. runtime, OS, framework, or backend) and route through
     whatever isolated validation/sandbox check fits the skill's domain.
2. **Plan-Time Skill Sweep (for planning/multi-step skills):**
   - Before presenting a plan or specification, instruct the agent to scan the target
     skill's compact `INDEX.md` files once and record a compact strategy/pitfall mapping
     (`Requirement | Selected approach | Status (validated/proposed) | Compatibility/Scope |
     Source module (L-range) | Pre-flight pitfall | How to verify | Real tradeoff`).
3. **Mid-Task Skill Re-Check:**
   - Require re-checking **all** relevant indexes in the target skill (e.g. defaults/strategies,
     recipes/patterns, domain guides, verification docs, and `lessons/INDEX.md`) whenever a
     new problem, defect, or user requirement emerges mid-task—*before* improvising a custom
     workaround.
4. **Align sibling collaboration/review docs:** Ensure every secondary doc in the skill
   matches `SKILL.md`'s decision policy (lead with validated defaults; present 1–3
   alternatives only for genuine tradeoffs).

---

## 5. Model-Agnostic Hygiene, Portability & Helper Parity

- **Design for any model and harness:** Avoid vendor-specific assumptions, proprietary tool
  syntax inside generic workflow steps, or prompts tuned to one model's quirks. Standard
  Markdown headings, explicit `L<start>–L<end>` line ranges, concise tables, and clear
  pre-flight tripwires improve reliability across every LLM family and context window.
- **Dependency/library freshness:** Never leave hardcoded obsolete library versions across
  docs and templates; replace them with a single loud placeholder (e.g., `__LIB_VERSION__`)
  or dynamic resolution plus an explicit lookup rule at project start.
- **Experimental toolchains opt-in:** Put alternative/experimental tools in clearly labeled
  opt-in sections, and ask the user about them only when relevant to the task.
- **No personal/project leaks:** Strip personal home paths, opaque internal ticket codes,
  and narrow single-project assumptions (make starter templates adaptive via conditional
  subsections for different deliverables/inputs).
- **Helper parity:** Fix any shipped script or template that violates a documented lesson
  (silent error swallowing, `0/0` false-green scoring, manifest clobbering, missing hook
  support) and remove stray `__pycache__`, `*.pyc`, and `.DS_Store` artifacts.
