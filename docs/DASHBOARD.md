# Dashboard Guide

Start the local dashboard:

```powershell
email-auto dashboard
```

The command prints a local URL such as `http://127.0.0.1:8765/`.

## What It Can Do

- Show setup issues from `.env`, contacts, and templates.
- Summarize contact, suppression, sent, reply, and response counts.
- Add contacts with opt-in and consent-source fields.
- Import and export CSV files.
- Preview the send queue before running CLI sends, with a compact queue scope count and consent rule summary.
- Filter contacts with read-only chips and counts (`All`, `Opt-in`, `Opt-out`, `Blank / other`, `Suppressed`, and exact `In queue` snapshot membership), plus live search that preserves focus and caret position.
- Filter replies by actual recorded reply statuses with counts, one-click filter reset, and distinct empty versus no-match states.
- Preview outreach messages without sending.
- Review collected replies and change `status`.
- Approve all currently filtered replies.
- Generate optional AI reply drafts.
- Mark replies as `approved` or `ready` before CLI response sending.
- Suppress addresses directly from a reply.
- Manually add addresses to the suppression list.
- Edit outreach and reply templates.
- Add local schedules for CLI commands.

## What It Will Not Do

The dashboard does not send mail. Real sending stays in the CLI and still requires explicit confirmation flags:

```powershell
email-auto send --send --confirm-consent
email-auto reply --send --confirm-reviewed
```

This separation is intentional. It keeps review comfortable in the browser while making real mail sends harder to trigger accidentally.

## Security

The dashboard binds to `127.0.0.1` by default and uses a random per-session token for API requests. Avoid binding it to a public network interface unless you understand the risk.

Add a local user to enable browser Basic Auth:

```powershell
email-auto user add admin
```

Use a custom port:

```powershell
email-auto dashboard --port 8899
```

Open the default browser:

```powershell
email-auto dashboard --open
```
