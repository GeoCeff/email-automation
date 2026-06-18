# Usage Guide

## Setup

Create local files:

```powershell
email-auto init
```

Edit `.env` with your mailbox settings and edit `data/contacts.csv` with opted-in contacts.

## Contacts CSV

Required column:

- `email`

Recommended columns:

- `first_name`
- `last_name`
- `company`
- `opt_in`
- `consent_source`
- `notes`

Only rows with `opt_in=yes` are used by default.

## Template Variables

Templates use Python-style braces. Any CSV column can be referenced:

```text
Hi {first_name},
I thought this might be useful for {company}.
```

Built-in variables:

- `{name}` combines first and last name when available.
- `{sender_name}` comes from `.env`.
- `{unsubscribe_text}` comes from `.env`.

## Outreach

You can use the dashboard for previews and review:

```powershell
email-auto dashboard
```

Preview:

```powershell
email-auto send --limit 10
```

Send:

```powershell
email-auto send --limit 10 --send --confirm-consent
```

Use `--limit 0` only when you intentionally want to process every eligible contact.

## Replies

Collect:

```powershell
email-auto collect --since-days 14
```

The collector checks `In-Reply-To` and `References` headers against `data/sent.csv`. To collect broader inbox mail, pass `--all-incoming`.

Before sending automated responses, open `data/replies.csv` and set `status=approved` or `status=ready` for rows you reviewed.

Preview:

```powershell
email-auto reply --limit 5
```

Send:

```powershell
email-auto reply --limit 5 --send --confirm-reviewed
```

## Suppression List

Manually suppress addresses:

```powershell
email-auto suppress person@example.com --reason unsubscribe
```

Collected replies that look like unsubscribe requests are added to `data/suppression.csv` automatically.
