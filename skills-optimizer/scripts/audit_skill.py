#!/usr/bin/env python3
"""
General-purpose, model- and OS-agnostic Agent Skill Auditor & Integrity Linter
(part of `skills-optimizer`).

Checks ANY skill directory for:
  1. SKILL.md YAML frontmatter (`name` and non-empty `description`, UTF-8 BOM safe).
  2. File size & line-count budget report (`--max-kb` default 32 KB warning / 46 KB hard cap,
     `--max-lines` default 750 warning / 800 hard cap).
  3. Broken internal Markdown links, broken `#fragment` heading anchors (CommonMark/GFM slug rules,
     skipping fenced code blocks), accidental `/root` links, links escaping `skill_root`, and
     valid GitHub `#L10` / `#L10-L20` line anchors.
  4. `L<start>-L<end>` TOC validity (start heading + end bound + section boundary) across self-TOCs,
     heading- or table-based `INDEX.md` files, and inline `[label](path)` + `L<start>-L<end>` spans
     (with or without inner backticks, single or comma-separated multi-spans).
  5. Markdown table column consistency (fence-aware for 3+/4+ backticks and `~~~`, flags rows
     missing a trailing `|` or containing unescaped `|`).
  6. Stray `__pycache__`, `*.pyc`, `.DS_Store` clutter, and optional `--ban "REGEX::reason"` rules.

Usage:
  python3 ~/.agents/skills/skills-optimizer/scripts/audit_skill.py /path/to/skill \
      [--max-kb 32] [--max-lines 750] [--strict-size] [--ban "REGEX::reason"] \
      [--allow-pattern "REGEX"] [--json]
"""

import argparse
import json
import os
import pathlib
import re
import sys


SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv"}


def iter_non_fenced_lines(lines):
    """Yield `(1-based line_no, line)` outside CommonMark ``` / ~~~ fenced code blocks."""
    fence_char = None
    fence_len = 0
    for idx, line in enumerate(lines, 1):
        m = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence_char is None:
            if m:
                ch = m.group(1)[0]
                rest = m.group(2)
                # CommonMark: backtick info strings cannot contain backticks
                if ch == "`" and "`" in rest:
                    yield idx, line
                    continue
                fence_char = ch
                fence_len = len(m.group(1))
                continue
            yield idx, line
        else:
            if m and m.group(1)[0] == fence_char and len(m.group(1)) >= fence_len and m.group(2).strip() == "":
                fence_char = None
                fence_len = 0


def strip_inline_code_outside_links(line):
    """Mask inline backtick spans that do NOT live inside a Markdown link's `[label](target)` so
    syntax examples like `` `[doc](path)` `` are ignored while `` [`file.md`](missing.md) `` stays intact."""
    out = []
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch == "`":
            # Measure backtick run length
            j = i
            while j < n and line[j] == "`":
                j += 1
            tick_len = j - i
            close = line.find("`" * tick_len, j)
            if close != -1:
                # Preserve backtick span if it appears inside `[ ... ](` (link label)
                # Heuristic: we are right after `[` or inside `[...` before `](`
                prev = "".join(out)
                last_lb = prev.rfind("[")
                last_rb = prev.rfind("]")
                inside_label = last_lb > last_rb and "](" in line[close + tick_len :]
                if inside_label:
                    out.append(line[i : close + tick_len])
                else:
                    out.append(" " * (close + tick_len - i))
                i = close + tick_len
                continue
        out.append(ch)
        i += 1
    return "".join(out)


def github_slug(heading_text):
    s = heading_text.strip()
    # Strip optional closing ATX hashes (`## Heading ##`)
    s = re.sub(r"\s+#+\s*$", "", s)
    # Strip inline HTML tags (`<code>`, `<span>`, etc.)
    s = re.sub(r"<[^>]+>", "", s)
    # Unwrap Markdown links `[text](url)` -> `text`
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = s.lower()
    s = re.sub(r"[`*_~\\]", "", s)
    s = re.sub(r"[^\w\s-]", "", s)
    return s.strip().replace(" ", "-")


def extract_heading_slugs(path):
    slugs = set()
    counts = {}
    with open(path, encoding="utf-8-sig", errors="ignore") as fh:
        lines = fh.read().splitlines()
    for _, line in iter_non_fenced_lines(lines):
        m = re.match(r"^ {0,3}#{1,6}[ \t]+(.+)$", line)
        if not m:
            continue
        base = github_slug(m.group(1))
        if not base:
            continue
        n = counts.get(base, 0)
        counts[base] = n + 1
        slugs.add(base if n == 0 else f"{base}-{n}")
    return slugs


def split_table_cells(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith(r"\|"):
        s = s[:-1]
    return re.split(r"(?<!\\)\|", s)


def check_frontmatter(skill_md_path, errors):
    txt = open(skill_md_path, encoding="utf-8-sig", errors="ignore").read()
    m = re.match(r"^---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", txt, re.S)
    if not m:
        errors.append("[FRONTMATTER] SKILL.md is missing YAML frontmatter (`--- ... ---`)")
        return
    fm_lines = m.group(1).splitlines()

    def has_nonempty_key(key):
        for i, ln in enumerate(fm_lines):
            km = re.match(rf"^{key}:[ \t]*(.*)$", ln)
            if not km:
                continue
            val = km.group(1).strip()
            if val in (">-", ">", "|-", "|"):
                # Multiline YAML block scalar: must have at least one non-empty indented line following
                for nxt in fm_lines[i + 1 :]:
                    if nxt.startswith((" ", "\t")):
                        if nxt.strip():
                            return True
                    else:
                        break
                return False
            # Reject empty string or bare quotes
            if val and val not in ('""', "''"):
                return True
            return False
        return False

    if not has_nonempty_key("name"):
        errors.append("[FRONTMATTER] SKILL.md frontmatter missing non-empty `name:`")
    if not has_nonempty_key("description"):
        errors.append("[FRONTMATTER] SKILL.md frontmatter missing non-empty `description:`")


def path_is_inside(child, parent):
    try:
        pathlib.Path(child).resolve().relative_to(pathlib.Path(parent).resolve())
        return True
    except ValueError:
        return False


def audit_skill(skill_root, max_kb=32, max_lines=750, strict_size=False, extra_bans=None, allow_patterns=None):
    skill_root = os.path.abspath(skill_root)
    skill_md = os.path.join(skill_root, "SKILL.md")
    errors = []
    warnings = []

    def empty_result(errs):
        return {
            "skill_root": skill_root,
            "ok": len(errs) == 0,
            "markdown_files": 0,
            "code_files": 0,
            "total_md_bytes": 0,
            "total_md_approx_tokens": 0,
            "readme_bytes": 0,
            "skill_md_bytes": 0,
            "errors": errs,
            "warnings": [],
            "files": [],
        }

    if not os.path.isfile(skill_md):
        return empty_result([f"[MISSING] No SKILL.md found in {skill_root}"])

    # Pre-compile custom bans and allowlists cleanly
    bans = []
    for item in extra_bans or []:
        pat, reason = item.split("::", 1) if "::" in item else (item, f"matched custom ban `{item}`")
        try:
            re.compile(pat)
        except re.error as exc:
            return empty_result([f"[CLI_ERROR] Invalid --ban regex {pat!r}: {exc}"])
        bans.append((pat, reason))

    compiled_allows = []
    for ap_pat in allow_patterns or []:
        try:
            compiled_allows.append(re.compile(ap_pat))
        except re.error as exc:
            return empty_result([f"[CLI_ERROR] Invalid --allow-pattern regex {ap_pat!r}: {exc}"])

    check_frontmatter(skill_md, errors)

    root_path = pathlib.Path(skill_root)
    md_files = []
    code_files = []
    code_exts = {".py", ".sh", ".js", ".ts", ".mjs", ".cjs", ".html"}

    for dirpath, dirnames, filenames in os.walk(root_path):
        rel_dir = pathlib.Path(dirpath).relative_to(root_path)
        # Detect stray __pycache__ before pruning traversal
        if "__pycache__" in dirnames:
            pc_rel = str((rel_dir / "__pycache__").as_posix()) if str(rel_dir) != "." else "__pycache__"
            errors.append(f"[BLOAT] Remove stray bytecode directory: {pc_rel}")
        # Prune ignored directories OS-agnostically
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in sorted(filenames):
            full_p = os.path.join(dirpath, fn)
            rel_p = str((rel_dir / fn).as_posix()) if str(rel_dir) != "." else fn
            if fn == ".DS_Store" or fn.endswith(".pyc"):
                errors.append(f"[BLOAT] Remove stray artifact: {rel_p}")
                continue
            ext = os.path.splitext(fn)[1].lower()
            if ext == ".md":
                md_files.append(full_p)
            elif ext in code_exts:
                code_files.append(full_p)

    max_bytes = max_kb * 1024
    hard_trunc_bytes = 46080
    hard_trunc_lines = 800
    slug_cache = {}
    lines_cache = {}
    file_stats = []
    total_md_bytes = 0
    readme_bytes = 0

    def get_lines(p):
        if p not in lines_cache:
            lines_cache[p] = open(p, encoding="utf-8-sig", errors="ignore").read().splitlines()
        return lines_cache[p]

    def check_span(src_rel, label_str, tgt_lines, s_ln, e_ln, require_heading_start=True):
        if s_ln < 1 or e_ln < s_ln or e_ln > len(tgt_lines):
            errors.append(
                f"[TOC] {src_rel}: invalid range L{s_ln}–L{e_ln} (file has {len(tgt_lines)} lines) in {label_str}"
            )
            return
        if require_heading_start:
            if not re.match(r"^ {0,3}#{2,3}[ \t]+", tgt_lines[s_ln - 1]):
                errors.append(f"[TOC] {src_rel}: {label_str} -> L{s_ln} is {tgt_lines[s_ln - 1]!r}")
            k = e_ln
            while k < len(tgt_lines) and tgt_lines[k].strip() in ("", "---"):
                k += 1
            if k < len(tgt_lines) and not re.match(r"^ {0,3}#{2,3}[ \t]+", tgt_lines[k]):
                errors.append(
                    f"[TOC] {src_rel}: {label_str} -> L{e_ln} ends mid-section (next line L{k+1}: {tgt_lines[k][:60]!r})"
                )

    for f in md_files:
        rel = pathlib.Path(f).relative_to(root_path).as_posix()
        b = os.path.getsize(f)
        lines = get_lines(f)
        if rel == "README.md":
            readme_bytes = b
        else:
            total_md_bytes += b
        file_stats.append({"file": rel, "lines": len(lines), "bytes": b, "approx_tokens": b // 4})

        # Size & line-count budgets (exempt human README.md from agent context caps)
        if rel != "README.md":
            if b > hard_trunc_bytes:
                errors.append(f"[TRUNCATION_RISK] {rel}: {b} bytes ({b/1024:.1f} KB) exceeds 46 KB single-read limit")
            elif b > max_bytes:
                msg = f"[SIZE] {rel}: {b} bytes ({b/1024:.1f} KB) exceeds {max_kb} KB target"
                (errors if strict_size else warnings).append(msg)
            if len(lines) > hard_trunc_lines:
                errors.append(f"[TRUNCATION_RISK] {rel}: {len(lines)} lines exceeds 800-line single-read limit")
            elif len(lines) > max_lines:
                msg = f"[LINES] {rel}: {len(lines)} lines exceeds {max_lines}-line target"
                (errors if strict_size else warnings).append(msg)
            if rel == "SKILL.md" and b > 20 * 1024:
                warnings.append(f"[SIZE_WARN] SKILL.md is {b/1024:.1f} KB (~{b//4} tokens); aim for <= 18 KB")

        # Parse line-by-line outside CommonMark fenced code blocks
        cur_index_file = None
        cur_index_lines = []
        expected_cols = None
        is_index_md = os.path.basename(f) == "INDEX.md"
        prev_line_no = 0

        for idx_l, raw_ln in iter_non_fenced_lines(lines):
            if idx_l != prev_line_no + 1:
                expected_cols = None  # crossed a fenced block
            prev_line_no = idx_l

            clean_ln = strip_inline_code_outside_links(raw_ln)

            # 1. Links & #fragment anchors (preserving backtick-labeled links!)
            for m in re.finditer(r"\[([^\]]+)\]\(([^)#\s]+)?(#[^)\s]+)?\)", clean_ln):
                tgt, anc = m.group(2) or "", m.group(3) or ""
                if not tgt and not anc:
                    continue
                if tgt.startswith(("http://", "https://", "mailto:")):
                    continue
                if tgt.startswith("/"):
                    errors.append(f"[LINK] {rel}:L{idx_l}: root-relative link is not portable: {m.group(0)}")
                    continue
                full = f if not tgt else os.path.normpath(os.path.join(os.path.dirname(f), tgt))
                if not os.path.exists(full):
                    errors.append(f"[LINK] {rel}:L{idx_l}: broken target {m.group(0)}")
                    continue
                if tgt and not path_is_inside(full, skill_root):
                    warnings.append(f"[PORTABILITY] {rel}:L{idx_l}: link escapes skill root: {m.group(0)}")
                if anc and os.path.isfile(full) and full.endswith(".md"):
                    # Accept valid GitHub `#L10` / `#L10-L20` line-number fragments
                    lm = re.match(r"^#L(\d+)(?:-L(\d+))?$", anc)
                    if lm:
                        t_lines = get_lines(full)
                        ls_n = int(lm.group(1))
                        le_n = int(lm.group(2) or ls_n)
                        if ls_n < 1 or le_n < ls_n or le_n > len(t_lines):
                            errors.append(f"[ANCHOR] {rel}:L{idx_l}: line anchor {m.group(0)} out of bounds ({len(t_lines)} lines)")
                    else:
                        if full not in slug_cache:
                            slug_cache[full] = extract_heading_slugs(full)
                        slug = anc[1:].lower()
                        if slug not in slug_cache[full]:
                            errors.append(
                                f"[ANCHOR] {rel}:L{idx_l}: missing fragment {m.group(0)} in {pathlib.Path(full).relative_to(root_path).as_posix()}"
                            )

            # 2. Track active section target in INDEX.md (`## [Title](file.md)`)
            if is_index_md:
                mh = re.match(r"^## \[[^\]]+\]\(([^)#\s]+)\)", clean_ln)
                if mh:
                    cand = os.path.normpath(os.path.join(os.path.dirname(f), mh.group(1)))
                    if os.path.isfile(cand):
                        cur_index_file = cand
                        cur_index_lines = get_lines(cand)

            # 3. Validate inline `[label](path.md[#anc])` followed by 1+ `L<start>-L<end>` spans (works in bullets, prose, and table cells!)
            inline_hits = set()
            for m in re.finditer(
                r"\[([^\]]+)\]\(([^)#\s]+\.md)(?:#[^)\s]+)?\)\s*\(?(?:`?L\d+[–-]L\d+`?(?:,\s*)?)+\)?",
                clean_ln,
            ):
                tgt_rel = m.group(2)
                full_t = os.path.normpath(os.path.join(os.path.dirname(f), tgt_rel))
                if not os.path.isfile(full_t):
                    continue
                t_lines = get_lines(full_t)
                for sm in re.finditer(r"L(\d+)[–-]L(\d+)", m.group(0)):
                    inline_hits.add((m.start() + sm.start(), m.start() + sm.end()))
                    check_span(rel, f"L{idx_l} {tgt_rel} {sm.group(0)}", t_lines, int(sm.group(1)), int(sm.group(2)), require_heading_start=False)

            # 4. Validate bullet TOC lines (`- Heading (`L10–L20`)`) — never validate cross-file bullets against `self`!
            mi = re.match(r"^\s*- (.+?) \(`?L(\d+)[–-]L(\d+)`?\)\s*$", clean_ln)
            if mi:
                # If bullet already had an explicit link to another .md file, it was validated by #3 above!
                has_external_md_link = bool(re.search(r"\]\([^)#\s]+\.md(?:#[^)\s]+)?\)", mi.group(1)))
                if not has_external_md_link:
                    if is_index_md and cur_index_file:
                        check_span(rel, f"L{idx_l} {raw_ln.strip()}", cur_index_lines, int(mi.group(2)), int(mi.group(3)), True)
                    elif not is_index_md:
                        check_span(rel, f"L{idx_l} {raw_ln.strip()}", lines, int(mi.group(2)), int(mi.group(3)), True)

            # 5. Markdown table column consistency (including rows missing trailing `|`)
            stripped = raw_ln.strip()
            if stripped.startswith("|"):
                if not stripped.endswith("|") or stripped.endswith(r"\|"):
                    errors.append(f"[TABLE] {rel}:L{idx_l} table row missing closing `|`: {stripped[:80]}")
                    expected_cols = None
                else:
                    cols = len(split_table_cells(stripped))
                    if expected_cols is None:
                        expected_cols = cols
                    elif cols != expected_cols:
                        errors.append(f"[TABLE] {rel}:L{idx_l} has {cols} cols (expected {expected_cols}): {stripped[:80]}")
            else:
                expected_cols = None

    # 6. Optional --ban pattern checks across markdown + shipped code files
    #    (skip linter scripts themselves so ban-pattern definitions don't self-flag)
    if bans:
        for f in md_files + code_files:
            if os.path.basename(f) in ("audit_skill.py", "check_skill.py"):
                continue
            rel = pathlib.Path(f).relative_to(root_path).as_posix()
            txt = open(f, encoding="utf-8-sig", errors="ignore").read()
            for pat, desc in bans:
                for m in re.finditer(pat, txt):
                    matched = m.group(0)
                    if any(ap.search(matched) for ap in compiled_allows):
                        continue
                    ln_no = txt[: m.start()].count("\n") + 1
                    errors.append(f"[BANNED] {rel}:L{ln_no} matched {desc}: {matched!r}")

    return {
        "skill_root": skill_root,
        "ok": len(errors) == 0,
        "markdown_files": len(md_files),
        "code_files": len(code_files),
        "total_md_bytes": total_md_bytes,
        "total_md_approx_tokens": total_md_bytes // 4,
        "readme_bytes": readme_bytes,
        "skill_md_bytes": os.path.getsize(skill_md),
        "errors": errors,
        "warnings": warnings,
        "files": file_stats,
    }


def main():
    ap = argparse.ArgumentParser(description="Audit and lint an Agent Skill directory.")
    ap.add_argument("skill_dir", nargs="?", default=".", help="Path to target skill directory")
    ap.add_argument("--max-kb", type=int, default=32, help="Target max KB per agent markdown file (default: 32)")
    ap.add_argument("--max-lines", type=int, default=750, help="Target max lines per agent markdown file (default: 750)")
    ap.add_argument("--strict-size", action="store_true", help="Treat --max-kb / --max-lines exceedances as hard errors")
    ap.add_argument("--ban", action="append", default=[], help="Banned pattern `REGEX::reason` (repeatable)")
    ap.add_argument("--allow-pattern", action="append", default=[], help="Regex exempting matches from --ban checks (repeatable)")
    ap.add_argument("--json", action="store_true", help="Print JSON report")
    args = ap.parse_args()

    res = audit_skill(
        args.skill_dir,
        max_kb=args.max_kb,
        max_lines=args.max_lines,
        strict_size=args.strict_size,
        extra_bans=args.ban,
        allow_patterns=args.allow_pattern,
    )
    if args.json:
        print(json.dumps(res, indent=2))
        sys.exit(0 if res["ok"] else 1)

    print(f"Skill: {res['skill_root']}")
    if res["files"]:
        print(f"{'FILE':52s} {'LINES':>6s} {'BYTES':>8s} {'~TOKENS':>8s}")
        print("-" * 78)
        for fs in res["files"]:
            print(f"{fs['file']:52s} {fs['lines']:6d} {fs['bytes']:8d} {fs['approx_tokens']:8d}")
        print("-" * 78)
        print(
            f"AGENT MD: {res['markdown_files'] - (1 if res['readme_bytes'] else 0)} files "
            f"({res['total_md_bytes']} B / ~{res['total_md_approx_tokens']} tok) | "
            f"README: {res['readme_bytes']} B | Code: {res['code_files']} files | "
            f"SKILL.md: {res['skill_md_bytes']} B (~{res['skill_md_bytes']//4} tok)"
        )
    for w in res["warnings"]:
        print("  WARN:", w)
    if res["errors"]:
        print(f"\nFAILED with {len(res['errors'])} error(s):")
        for e in res["errors"]:
            print("  -", e)
        sys.exit(2 if any(e.startswith("[CLI_ERROR]") for e in res["errors"]) else 1)
    print("\nAUDIT_SKILL_OK: 0 errors!")


if __name__ == "__main__":
    main()
