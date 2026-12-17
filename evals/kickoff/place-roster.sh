#!/usr/bin/env bash
# Shared scaffold step for the kickoff cases. Run from a case's place-files.sh, with the sandbox as cwd and the case's
# own files already copied in. Installs the agent roster and rules as committed at git ref ROSTER_REF (default HEAD) of
# the repo this script lives in, so an arm is a commit, not the working tree. Then commits the sandbox as a git repo.
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
ref="${ROSTER_REF:-HEAD}"
adir=skills/kickoff/references/agents
git -C "$root" rev-parse --verify -q "$ref^{commit}" >/dev/null || { echo "place-roster: bad ref $ref" >&2; exit 1; }
mkdir -p .claude/agents
agents=$(git -C "$root" ls-tree --name-only "$ref" "$adir/" | grep '\.md$' || true)
[ -n "$agents" ] || { echo "place-roster: no agents at $ref:$adir" >&2; exit 1; }
for p in $agents skills/review/reviewer.md; do
  git -C "$root" show "$ref:$p" > ".claude/agents/$(basename "$p")"
done
{
  [ -f CLAUDE.md ] && { cat CLAUDE.md; echo; }
  git -C "$root" show "$ref:skills/kickoff/references/rules.template.md" |
    sed -e 's|{{chat_language}}|English|g' -e 's|{{repo_language}}|English|g' \
        -e 's|{{skill_dir}}|~/.claude/skills/kickoff|g'
} > CLAUDE.md.new
mv CLAUDE.md.new CLAUDE.md
git init -q -b master && git add -A && git -c user.email=t@t -c user.name=t commit -qm "base"
