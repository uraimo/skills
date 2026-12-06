# Phase 5 — Adversarial Skill Review Playbook

Never assume a refactor is clean just because the files look tidy. Run an independent,
read-only adversarial review before closing:

- **Default route (always works with one model):** Run the adversarial review prompt below
  in a fresh/independent pass (or dedicated read-only subagent) using the active model. This
  requires zero extra accounts, CLIs, or subscriptions.
- **Suggested optional upgrade (multi-model cross-check):** Before starting Phase 5, briefly
  **suggest** an optional cross-model review if the user has access to additional model
  families or CLIs (e.g., pairing two different providers/families). In practice, distinct
  model families catch strongly complementary issues—one may spot reproducible code/edge-case
  bugs in helper scripts while another catches misfiled lessons, scope contradictions, or
  broken anchors. Keep it **strictly optional**: if the user prefers or only has access to
  one model, proceed cleanly on the default route.

---

## 1. Severity Rubric

- **`CRITICAL`**: Reproducible bug in a shipped script/template (e.g. `0/0` evaluator false
  pass), Turn-1 gotchas or symptom triage rows pointing to files that lack the lesson,
  unvalidated/incompatible recipes recommended as proven defaults, or misleading rules that
  cause the default toolchain to break.
- **`MAJOR`**: Broken `#fragment` anchors, misfiled lessons outside the phase/archetype
  route that needs them, helper scripts contradicting documented lessons, project-specific
  leaks breaking portability (personal home paths, wrong template assumptions), stale CLI commands
  or library pins, or policy contradictions across docs.
- **`MINOR`**: Minor index tag edge cases, cosmetic prose splices, linter coverage gaps
  (e.g. `L<end>` or inline slice validation), stray `__pycache__/` files, or minor
  repetition in `SKILL.md`.

**Closure rule:** `PASS` or `PASS WITH MINOR POLISH` requires **`0 CRITICAL` and
`0 MAJOR`** backed by a clean `scripts/audit_skill.py` run.

---

## 2. Reusable Adversarial Skill Review Prompt

```text
You are conducting an independent, read-only adversarial architectural review of the Agent
Skill located at `<SKILL_DIR>`. Do NOT modify any files — inspect the actual files, scripts,
and templates thoroughly (you may run read-only checks such as the skill linter).

## Context *(optional — omit for standalone audits)*
<If auditing a refactor, summarize the structural split, routing additions, pitfall wiring,
status/compatibility split, and helper/template fixes performed in Phases 3–4.>

## Objectives to Audit Strictly Against
1. Context Efficiency & Gradual Discovery: minimal Turn-1 and per-phase byte cost, accurate
   line-range routing, zero broken links or `#fragment` anchors, zero files risking truncation.
2. 100% Pitfall Avoidance: agents reliably encounter the right pitfall *before* coding,
   every Turn-1 gotcha and symptom index entry resolves to real backing content, and shipped
   helper scripts/templates embody the documented lessons.
3. Proactive Informed Decision-Making: agents lead with live-validated defaults, never
   promote `proposed` or incompatible-runtime options as proven defaults, and re-check all
   relevant indexes when new problems arise mid-task.
4. Model-Agnostic Portability & 100% Technical Preservation: generic across any LLM/harness
   and OS, works cleanly across all advertised deliverables/inputs/archetypes with zero
   technical loss, zero policy contradictions, and zero personal/project-specific leaks.

## Instructions
Inspect `SKILL.md`, all `INDEX.md` files, key templates, all shipped `scripts/`, and
spot-check representative leaf docs across every domain.

Respond with:
1. Executive Assessment across all 4 objectives.
2. Ranked Findings (`CRITICAL` / `MAJOR` / `MINOR`) with exact filenames and line numbers.
3. Concrete, prioritized remediation steps.
4. Verdict: `PASS`, `PASS WITH MINOR POLISH`, or `NEEDS REVISION`.
```

---

## 3. Multi-Model CLI Tips (When User Requests Cross-Model Audit)

- Always run reviewers **read-only** and save full outputs to a scratch directory (never
  pollute the skill directory with review logs).
- Guard CLI flag quirks:
  - **Codex CLI:** `codex exec -m <model> --skip-git-repo-check --ephemeral -s read-only -C <skill_dir> -o <out.md> "<prompt>" < /dev/null`
  - **Claude Code CLI:** `cd <skill_dir> && claude -p --model <model> --allowedTools "Read,Glob,Grep" < <scratch>/prompt.txt > <scratch>/out.md` (pass the prompt via stdin so variadic `--allowedTools` doesn't swallow prompt words).
  - **Antigravity CLI (`agy`):** place `--model`, `--effort`, and `--print-timeout 600s`
    *before* `-p="..."` and attach the prompt with `=`.
- Synthesize consensus vs. unique findings across models before fixing, then re-run the
  automated linter (`scripts/audit_skill.py`) and any helper unit tests.
