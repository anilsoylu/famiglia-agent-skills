# Postiz: publish and schedule

[Postiz](https://github.com/gitroomhq/postiz-app) schedules to TikTok and Instagram. It is free when self-hosted. Checked
against v2.31 and its docs in December 2026.

## Know this about TikTok first

- A self-hosted Postiz uses the user's own TikTok developer app. Until TikTok audits that app, direct posts are visible
  only to the account owner. TikTok's guidelines reject tools that only upload to "the account(s) you or your team
  manages", so don't promise that an audit will pass.
- What works without the audit is **inbox mode** (`content_posting_method: UPLOAD`). The post arrives as a notification
  in the TikTok app and the user finishes it there within 24 hours. TikTok allows 5 unfinished uploads per account in 24
  hours.
- In inbox mode TikTok keeps only the title and text. The AI label, the "your brand" disclosure, music and visibility are
  set on the phone. Put these steps in the approval table.
- Postiz reports an inbox post as published. Tell the user it is in the inbox until they confirm it is live.
- Postiz's `video_made_with_ai` doesn't reach photo posts, even in direct mode. Set the label on the phone.

## Schedule approved posts

1. Upload the files. The MCP takes media only by URL, so local files go through the API:
   `python3 <skill>/scripts/postiz_upload.py tt/*.jpg` prints an `id` and a `path` for each. It needs `POSTIZ_API_KEY` and, when
   self-hosted, `POSTIZ_API_URL=https://<host>/api` in the user's shell.
2. `integrationList`: match the account by its handle. Two accounts with similar names? Ask.
3. `integrationSchema` for the platform, then `integrationSchedulePostTool` with the `path` values as `attachments`, in
   slide order. `date` is UTC: convert it and show both times.
4. `postsListTool` for the same dates. Compare the account, time, number of files and caption with the approved table and
   list every difference.

Use `type: draft` for a first test. Never use `now` unless the user asked for that post to go out immediately.

| Setting | TikTok (inbox) | Instagram |
|---|---|---|
| `__type` | `tiktok` | `instagram` (through a Facebook page) or `instagram-standalone` |
| Method | `content_posting_method: UPLOAD` | `post_type: post`, also for Reels |
| AI label | on the phone | `made_with_ai: true` |
| Paid partnership | on the phone | `paid_partnership: true`, only on `instagram` |
| Still required by the API | `privacy_level`, `duet`, `stitch`, `comment`, `autoAddMusic`, `brand_content_toggle`, `brand_organic_toggle` | – |

No MCP in this agent? `POST /public/v1/posts` takes the same data: https://docs.postiz.com/public-api/posts/create

## Connect the agent

Claude Code: `claude mcp add --transport http postiz https://<host>/mcp-oauth-dynamic`, then `/mcp` to sign in. Codex:
`codex mcp add postiz --url https://<host>/mcp-oauth-dynamic`. This signs in through the browser and needs no key.

Self-hosted, check that address first: `curl -i https://<host>/mcp-oauth-dynamic` must answer 401. A redirect to `/auth`
means the Postiz image sends the path to its web page (seen in v2.31.0). Then do one of these:

- In the reverse proxy, send `/mcp`, `/mcp-oauth-dynamic` and `/.well-known/oauth-*` to port 3000 of the Postiz container,
  ahead of the rule for port 5000. In Traefik these are labels on the Postiz service. Sign-in then works.
- Or use `https://<host>/api/mcp` with the header `Authorization: Bearer <API key>`, read from the environment. Don't put
  the key in the URL: it ends up in config files and logs.

## Self-host it

Do this only when the user asks, on a server they name.

1. **Needs:** Docker, about 4 GB of free memory (Postiz runs with Postgres, Redis, Temporal and Elasticsearch), and a
   public HTTPS domain. TikTok downloads the media from that domain, so a private address won't work.
2. **Install:** Coolify has a Postiz service; otherwise use the compose file from the Postiz docs. Pin a version instead of
   `latest`, and expose only Postiz itself. A ready-made template can be behind on security fixes, so compare its version
   with the latest release.
3. **Close registration:** start with `DISABLE_REGISTRATION=true`. Postiz still accepts the very first account, so the
   user signs up right after the start. Then confirm that a second sign-up is refused.
4. **Back up** the Postgres database, the uploads volume and, if you set one, `ENCRYPTION_KEY`: without it the connected
   accounts can't be read back.
5. **Check:** the page opens over HTTPS, an uploaded file opens from outside, and `integrationList` answers.
6. **TikTok app** (developers.tiktok.com): add Login Kit and the Content Posting API, set the redirect
   `https://<host>/integrations/social/tiktok`, and verify the media domain. Try a sandbox first: it needs no app
   review and takes up to 10 of the user's accounts, but offers no public direct posts.
7. **Instagram app** (developers.facebook.com): needs a professional account. Redirect:
   `https://<host>/integrations/social/instagram`, or `instagram-standalone` for the version without a Facebook page.

The user enters every client secret in the server's settings. It doesn't belong in the chat.
