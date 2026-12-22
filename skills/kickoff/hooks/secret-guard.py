#!/usr/bin/env python3
"""UserPromptSubmit hook: stops a prompt that holds a live-looking credential before Claude sees it.

A key in a prompt stays in the transcript and can't be taken back. Matches only formats with a fixed prefix, so
ordinary text, public keys (PostHog `phc_`, Stripe `pk_`) and local database URLs (localhost, a compose service) pass; a plain password without
such a prefix is not caught. A prompt that starts with `secret:` is let through on purpose, with a note
that tells Claude how to handle the value. The reason names the kind of key, never its value, and is Turkish when the
kickoff profile's chat language is. Always exits 0, so a bug here never breaks the session.

Usage (from ~/.claude/settings.json): python3 ~/.claude/hooks/famiglia/secret-guard.py
"""
import json, re, sys
from pathlib import Path

OVERRIDE = "secret:"
REASON = {
    "en": "Your message holds a {kinds}, so it was not sent to Claude. Put the value in a git-ignored .env file and write "
          "only the variable's name. To send it on purpose, start the message with `secret:`.",
    "tr": "Mesajında gizli bir değer var ({kinds}), Claude'a gönderilmedi. Değeri .env dosyasına koy ve sadece değişkenin "
          "adını yaz. Bilerek göndermek istiyorsan mesajın başına `secret:` ekle.",
}

KINDS = {
    "Sentry token": r"\bsntry[su]_[\w=+/-]{20,}",
    "GitHub token": r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,})",
    "Anthropic or OpenAI key": r"\bsk-(ant-|proj-|svcacct-)[\w-]{20,}|\bsk-[A-Za-z0-9]{40,}\b",
    "AWS access key": r"\b(AKIA|ASIA)[0-9A-Z]{16}\b",
    "Stripe secret key": r"\b[sr]k_live_[A-Za-z0-9]{20,}|\bwhsec_[A-Za-z0-9+/=]{24,}",
    "npm token": r"\bnpm_[A-Za-z0-9]{36}\b",
    "Slack token": r"\bxox[abeprs]-[\w-]{20,}",
    "Google API key": r"\bAIza[\w-]{35}",
    "Supabase token": r"\bsbp_[a-f0-9]{40}\b",
    "PostHog personal key": r"\bphx_\w{30,}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "database URL with a password": r"\b(postgres(ql)?|mysql|mongodb(\+srv)?|rediss?)://[^:\s/@]*:[^@\s/\"'${<]{6,}@"
                                    r"(?!127\.0\.0\.1)[\w-]+\.",  # a host with no dot is localhost or a compose service
}


def language():
    try:
        profile = json.loads((Path.home() / ".config" / "kickoff" / "profile.json").read_text())
        return "tr" if profile.get("chat_language", "").lower() in ("turkish", "türkçe", "tr") else "en"
    except (OSError, ValueError, AttributeError):
        return "en"


def main():
    prompt = json.load(sys.stdin).get("prompt") or ""
    start = prompt.lstrip().lower()
    if start.startswith(OVERRIDE):
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": (
            "The user started this message with `secret:`: they share the credential in it on purpose, for the "
            "task they describe. The prefix is not part of the value. Use it only for that task. Never repeat it in a reply, commit, "
            "log, memory or plan file. If it has to be stored, put it in a git-ignored env file. When done, remind the "
            "user once to rotate it, because it stays in the transcript.")}}))
        return
    if start.startswith(("<task-notification", "<agent-message")):
        return
    found = [kind for kind, pattern in KINDS.items() if re.search(pattern, prompt)]
    if found:
        reason = REASON[language()].format(kinds=", ".join(found))
        print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
