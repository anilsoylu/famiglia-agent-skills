#!/usr/bin/env bash
# Shared scaffold step for the kickoff cases. Run from a case's place-files.sh, with the sandbox as cwd and the case's
# own files already copied in. Installs the agent roster and rules of the checkout this script lives in, so the arm
# under test is whatever checkout the eval runs from. Then commits the sandbox as a git repo.
set -eu
root="$(cd "$(dirname "$0")/../.." && pwd)"
mkdir -p .claude/agents
cp "$root"/skills/kickoff/references/agents/*.md "$root/skills/review/reviewer.md" .claude/agents/
{
  [ -f CLAUDE.md ] && { cat CLAUDE.md; echo; }
  sed -e 's|{{chat_language}}|English|g' -e 's|{{repo_language}}|English|g' \
      -e 's|{{skill_dir}}|~/.claude/skills/kickoff|g' "$root/skills/kickoff/references/rules.template.md"
} > CLAUDE.md.new
mv CLAUDE.md.new CLAUDE.md
git init -q -b master && git add -A && git -c user.email=t@t -c user.name=t commit -qm "base"
