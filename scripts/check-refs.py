#!/usr/bin/env python3
"""Lint the skills in skills/: frontmatter is valid and fits the Agent Skills spec (agentskills.io), and every file a
skill's markdown points to exists.

A reference is any `backticked` token ending in .md, .py, .sh, .json or a trailing / . It resolves against the skill dir,
then the skill's references/ dir, then the file's own dir. Vendored skills (vendor.json) only get the frontmatter check,
and a spec miss there is a warning: they stay byte-for-byte upstream.

Our own skills must also have numbered steps (a `1.` list item, `## 1.` heading or `**1.` label), a
`## If something fails` section with a failure -> fix table, a description of at most 60 words, and a SKILL.md under 500
lines.

The agent roster is linted too: skills/kickoff/references/agents/*.md plus skills/review/reviewer.md. Frontmatter is
parsed by the installer's own parse() (skills/kickoff/scripts/install-agents.py), so lint and installer agree. Checks:
`name` equals the file stem; `description`, `tools` and `effort` are present; `model` is haiku, sonnet or opus; an agent
whose body says "read-only" lists none of Write, Edit, Bash. The six kickoff agents (not reviewer.md) must carry the
five shared contract lines verbatim plus a `Return` report line, and stay under AGENT_MAX_BYTES. rules.template.md
stays under RULES_MAX_BYTES (lower it as the rules shrink). worker.md and tester.md carry a byte-identical
`## Verification loop` section.
"""
import importlib.util, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = re.compile(r"^(?=.{1,64}$)[a-z0-9]+(-[a-z0-9]+)*$")
REF = re.compile(r"`([\w./-]+\.(?:md|py|sh|json|mjs|cjs)|[\w./-]+/)`")
STEPS = re.compile(r"^\s*(?:#+ |\*\*)?1\.\s", re.M)
FAILS = re.compile(r"^## If something fails\n(.*?)(?=^## |\Z)", re.M | re.S)
IGNORE = {"AGENCY.md", "CLIENT.md", "HANDOFF.md", "LEDGER.md", "LINKS.md", "TECH.md", "REPORT.md", "STRATEGY.md",
          "SITE.md", "RULES.md", "CLAUDE.md", "geo.md", "keywords.md", "agency/", "docs/", "docs/product.md", "docs/design.md", "docs/security.md", "plans/", "briefs/", "pages/", "data/", "scratch/",
          "artifacts/", "README.md", "SKILL.md", "CONTRIBUTING.md", "AGENTS.md", "CODING_STANDARDS.md", "package.json", "app.json",
          "tsconfig.json", ".claude/settings.json", "package-lock.json", ".oxfmtrc.json", "target/",
          "shorts/", "shorts/notes.md", "shorts/experiments.md", "claims.md", "post.json"}
AGENT_MAX_BYTES = 5500
RULES_MAX_BYTES = 4554
MODELS = {"haiku", "sonnet", "opus"}
CONTRACT = ("- Open your report with the goal in your own words, in one sentence. If it contradicts the brief, stop and say so.",
            "- Label every claim measured (give the command or `file:line`), inferred, or guessed.",
            "- A problem that already exists on the base branch gets one line under `Pre-existing`, not a fix.",
            "- Anything you did outside the brief goes under `Out of brief`, never mixed into the rest.",
            "- If the work runs past about 10 minutes, don't go quiet: return a status (done, left, why it is slow) or cut the plan.")
VERIFY = re.compile(r"^## Verification loop\n.*?(?=^## |\Z)", re.M | re.S)


def frontmatter(p: Path) -> dict:
    m = re.match(r"^---\n(.*?)\n---\n", p.read_text(), re.S)
    if not m:
        return {}
    out, key = {}, None
    for line in m.group(1).splitlines():
        if re.match(r"^\w[\w-]*:", line):
            key, _, val = line.partition(":")
            out[key] = val.strip()
        elif key:
            out[key] += " " + line.strip()
    return out


DOUBLE_QUOTED = re.compile(r'"(?:[^"\\]|\\[0abtnvfre "/\\N_LP\t]|\\x[0-9A-Fa-f]{2}|\\u[0-9A-Fa-f]{4}|\\U[0-9A-Fa-f]{8})*"')
BLOCK_HEADER = re.compile(r"[>|][-+1-9]{0,2}(\s+#.*)?")  # `>` or `|`, then only indentation/chomping indicators
PLAIN_START = re.compile(r"""^[-?:,\[\]{}#&*!|>'"%@`]""")  # characters that can't start an unquoted YAML value


def scalar_error(val: str, first: bool = True) -> str:
    """Why a one-line frontmatter value won't parse as intended, or ''. Only the forms the skills use are accepted:
    a full double- or single-quoted string, or plain text with no YAML indicators in it."""
    if not first:  # a continuation line of an unquoted value: quotes are plain text, but '#' starts a comment
        if val[0] == "#":
            return "a continuation line starts with '#', which YAML reads as a comment; reword or quote the value"
    elif val[0] == '"':
        return "" if DOUBLE_QUOTED.fullmatch(val) else "double-quoted value with text after the closing quote or a bad escape"
    elif val[0] == "'":
        return "" if re.fullmatch(r"'(?:[^']|'')*'", val) else "single-quoted value with text after the closing quote"
    if first and PLAIN_START.match(val):
        return f"unquoted value starts with {val[0]!r}; quote it"
    if re.search(r":(\s|$)", val):
        return "unquoted value has ':' before a space or line end, which YAML reads as a key; quote it or reword"
    if re.search(r"\s#", val):
        return "unquoted value has ' #', and YAML drops the rest of the line as a comment; quote it or reword"
    return ""


def yaml_errors(p: Path) -> list:
    """Frontmatter lines that a YAML parser rejects or reads differently. The skills CLI skips a skill whose
    frontmatter doesn't parse. Accepts top-level `key: value`, `key: >` or `|` blocks, and a nested mapping such as
    `metadata:` with indented `key: value` lines. Anything else is reported."""
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", p.read_text(), re.S)
    out, key, style = [], None, None
    for line in (m.group(1).splitlines() if m else []):
        if not line.strip():
            continue
        indented = line[0] in " \t"
        km = re.match(r"^\s*([A-Za-z_][\w-]*):(?:\s+(.*))?$", line)
        if indented and style == "block":
            continue  # block scalar text: anything goes
        if indented and style == "plain":
            err = scalar_error(line.strip(), first=False)  # continuation of a multi-line unquoted value
        elif km and (not indented or style == "nested"):
            val = (km.group(2) or "").strip()
            if not indented:
                key = km.group(1)
                style = "nested" if not val else "block" if val[0] in ">|" else "plain" if val[0] not in "\"'" else "quoted"
            if not val:
                continue
            if val[0] in ">|":
                if BLOCK_HEADER.fullmatch(val):
                    continue
                err = "text after a `>` or `|` block header; move it to the next, indented line"
            else:
                err = scalar_error(val)
        else:
            err = "line is not `key: value`"
        if err:
            out.append(f"frontmatter {key or line.strip()!r}: {err}")
    return out


def agent_errors() -> list:
    """Problems in the agent roster files and the size of the shared rules template."""
    spec = importlib.util.spec_from_file_location("install_agents", ROOT / "skills/kickoff/scripts/install-agents.py")
    installer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(installer)
    kickoff = sorted((ROOT / "skills/kickoff/references/agents").glob("*.md"))
    errors = []
    for p in kickoff + [ROOT / "skills/review/reviewer.md"]:
        rel = p.relative_to(ROOT)
        try:
            meta, _ = installer.parse(p)
        except SystemExit as e:
            errors.append(f"{rel}: {e}"); continue
        text = p.read_text()
        body = text.split("\n---\n", 1)[1]
        for field in ("tools", "effort"):
            if not meta.get(field):
                errors.append(f"{rel}: frontmatter lacks `{field}`; add it")
        if meta["name"] != p.stem:
            errors.append(f"{rel}: frontmatter name is {meta['name']!r}; it must equal the file stem {p.stem!r}")
        if meta.get("model") not in MODELS:
            errors.append(f"{rel}: model is {meta.get('model')!r}; use one of {', '.join(sorted(MODELS))}")
        bad = installer.WRITE_TOOLS & set(meta["tools"])
        if "read-only" in body.lower() and bad:
            errors.append(f"{rel}: body says read-only but tools list {', '.join(sorted(bad))}; drop them or reword the body")
        if p in kickoff:
            errors += [f"{rel}: missing contract line, add it verbatim: {line}" for line in CONTRACT if line not in text.splitlines()]
            if not re.search(r"^Return", text, re.M):
                errors.append(f"{rel}: no line starting with `Return` (the report section); add one")
            if len(text.encode()) > AGENT_MAX_BYTES:
                errors.append(f"{rel}: {len(text.encode())} bytes, max is {AGENT_MAX_BYTES}; cut prose")
    loops = {}
    for name in ("worker", "tester"):
        m = VERIFY.search((ROOT / f"skills/kickoff/references/agents/{name}.md").read_text())
        if m:
            loops[name] = m.group(0).strip()
        else:
            errors.append(f"skills/kickoff/references/agents/{name}.md: no `## Verification loop` section; add it")
    if len(loops) == 2 and loops["worker"] != loops["tester"]:
        errors.append("worker.md and tester.md: `## Verification loop` sections differ; make them byte-identical")
    rules = ROOT / "skills/kickoff/references/rules.template.md"
    if len(rules.read_bytes()) > RULES_MAX_BYTES:
        errors.append(f"{rules.relative_to(ROOT)}: {len(rules.read_bytes())} bytes, max is {RULES_MAX_BYTES}; cut prose")
    return errors


def main() -> int:
    vendored = {n for s in json.loads((ROOT / "vendor.json").read_text())["sources"] for n in s["skills"]}
    errors, warnings = [], []
    for skill in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        sk = skill / "SKILL.md"
        if not sk.exists():
            errors.append(f"{skill.name}: no SKILL.md"); continue
        fm = frontmatter(sk)
        (warnings if skill.name in vendored else errors).extend(f"{skill.name}: {e}" for e in yaml_errors(sk))
        if fm.get("name") != skill.name:
            errors.append(f"{skill.name}: frontmatter name is {fm.get('name')!r}")
        desc = fm.get("description", "").strip("\"'>|- ")
        if len(desc) < 40:
            errors.append(f"{skill.name}: description missing or too short")
        spec = [m for ok, m in ((NAME.match(skill.name), "name must be 1-64 lowercase letters, digits or hyphens"),
                                (len(desc) <= 1024, f"description is {len(desc)} chars, spec max is 1024")) if not ok]
        if skill.name in vendored:
            warnings += [f"{skill.name}: {m}" for m in spec]
            continue
        errors += [f"{skill.name}: {m}" for m in spec]
        text = sk.read_text()
        lines, words = text.count("\n"), len(desc.split())
        fails = FAILS.search(text)
        errors += [f"{skill.name}: {m}" for ok, m in (
            (fails and re.search(r"^\|", fails.group(1), re.M), "no `## If something fails` section with a table"),
            (lines < 500, f"SKILL.md is {lines} lines, max is 499"),
            (words <= 60, f"description is {words} words, max is 60"),
            (STEPS.search(text), "no numbered steps")) if not ok]
        for md in skill.rglob("*.md"):
            if "evals" in md.parts:
                continue
            for ref in set(REF.findall(md.read_text())):
                if ref in IGNORE or "<" in ref or ref.startswith(("http", "~", "/", "sources/seo-prompt/", "sources/code-prompt/")) or "YYYY" in ref:
                    continue
                if not any((base / ref).exists() for base in (skill, skill / "references", md.parent)):
                    errors.append(f"{md.relative_to(ROOT)}: missing `{ref}`")
    errors += agent_errors()
    for w in warnings:
        print("WARN", w)
    for e in errors:
        print("FAIL", e)
    print("ok" if not errors else f"{len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
