# Phase 1 — Quantitative & Structural Audit Checklist

Before proposing any reorganization, collect exact measurements on the target skill. Never
guess bloat or claim savings without baseline numbers.

## 1. Run the Automated Baseline Auditor *(optional when `python3` + shell are available)*

```bash
python3 <skills_optimizer_dir>/scripts/audit_skill.py <target_skill_dir>
# Example:
python3 ~/.agents/skills/skills-optimizer/scripts/audit_skill.py /path/to/target-skill \
  --ban "<old_cli_or_monolith>::stale reference"
```

*(If running in a no-shell or restricted harness without `python3`, collect the same items
below via file listing, grep, and spot-reads.)*

Record from its output:
- Agent Markdown bytes & estimated tokens (`bytes / 4`, reported separately from human
  `README.md`), plus `SKILL.md` Turn-1 byte/token cost.
- Every file exceeding `--max-kb` (`32 KB` warning by default; hard error with
  `--strict-size`) or `46 KB` / `800 lines` (hard single-read truncation errors).
- Broken internal links, broken `#fragment` heading anchors, accidental `/root` links,
  escaping `../` links, invalid `L<start>–L<end>` TOC/inline spans, and malformed Markdown
  table rows (unescaped `|` or missing closing `|`).
- Stray `__pycache__` / `*.pyc` / `.DS_Store` artifacts, and any domain-specific stale CLIs
  or obsolete versions checked via `--ban` (also visually check for hardcoded personal home
  paths during manual inspection).

## 2. Manual Structural & Behavioral Audit

Inspect `SKILL.md`, `references/`, `templates/`, and `scripts/` across six lenses:

1. **Upfront & Entry-Phase Context Load:**
   - Measure total bytes of `SKILL.md` plus every doc the entry phase tells the agent to
     read. Flag any initial load over `~40 KB` or any rule that dumps large lookup/recipe
     monoliths before the user's request is even scoped.
2. **Monolith & Domain Coupling:**
   - List every file over `~25–30 KB` (or `~600` lines) with its `##` / `###` byte spans.
   - Flag multi-domain "everything buckets" where working on Domain A forces loading
     unrelated Domains B/C/D (e.g., loading database migrations during a frontend review, or
     underwater shaders during an interior build).
3. **Deliverable, Input & Archetype Routing:**
   - Does `SKILL.md` frontmatter `description` match all real user entry triggers?
   - Does `SKILL.md` route by **deliverable / task mode** first (e.g. *audit-only vs.
     refactor*, *plan-only vs. build vs. extend*, *diagnose vs. deploy*) before routing by
     domain archetype?
   - Does a read-only or planning request accidentally trigger full scaffolding?
4. **Pitfall Timing & Alignment:**
   - Are pitfalls only linked in a late debugging/optimization step, or wired proactively
     *before* the steps where those mistakes happen?
   - Does every Turn-1 gotcha and symptom-table entry actually exist in its linked target
     file (and is its scope accurate—e.g. optional-tool workarounds not framed as universal
     default rules)?
5. **Validated Defaults vs. Proposed / Experimental Options:**
   - Are live-validated defaults clearly separated from `proposed / unbenchmarked` ideas
     and platform/runtime-specific options (e.g. OS, compiler, GPU backend, or framework
     version)?
   - Do sibling process/collaboration docs agree with `SKILL.md` on leading with
     `(Recommended)` validated defaults vs. asking open-ended option questions?
6. **Shipped Scripts & Templates Parity:**
   - Audit every file in `scripts/` and `templates/` against the skill's own lessons:
     - Do shell/Python scripts swallow errors (`|| true`, deleted diagnostic logs)?
     - Do evaluators treat empty `0/0` inputs as `1.0` green pass?
     - Do manifest/config builders overwrite manual flags documented in the guides?
     - Do templates hardcode obsolete dependency versions in multiple places instead of
       using a single loud placeholder (e.g. `__LIB_VERSION__`) or dynamic resolution?
     - Do starter templates hardcode one past project's narrow assumptions instead of
       adapting to the task/deliverable?

## 3. Deliverable for Phase 2 Approval Gate

Present a concise proposal to the user containing:
1. **Concrete audit findings** (exact file paths, byte/line counts, and specific bugs).
2. **Proposed 3-tier layout** (which files split into which modules, which stay single
   opt-in files).
3. **Expected before/after context table** (Turn-1 load, entry-phase load, single topic
   lookup, pitfall lookup, max file size).
4. **Explicit policy questions** before editing:
   - 100% verbatim technical preservation (recommended default) vs. pruning niche topics?
   - Any large strictly-opt-in reference files to keep single-file with a line TOC?
