# Auto Response Email

Auto Response Email is a local, CSV-driven command-line tool for consent-first outreach:

- send personalized messages through SMTP
- collect replies through IMAP
- detect unsubscribe requests and maintain a suppression list
- prepare response drafts from collected replies
- require explicit review and consent confirmations before real sending
- keep CSV logs for auditing and deduplication

It is intentionally conservative. Dry runs are the default, outreach sends are capped at 25 messages per run unless you override the limit, and real sends require confirmation flags.

## Install

Use Python 3.11 or newer.

```powershell
python -m pip install -e .
email-auto init
```

Then edit `.env` and `data/contacts.csv`.

## First Run

Validate your local setup:

```powershell
email-auto doctor
```

Start the dashboard:

```powershell
email-auto dashboard
```

Open the printed local URL to review contacts, replies, templates, suppression lists, and previews.

Preview outreach:

```powershell
email-auto send --limit 5
```

Send outreach only after verifying permission:

```powershell
email-auto send --limit 5 --send --confirm-consent
```

Collect replies:

```powershell
email-auto collect --since-days 14
```

Review `data/replies.csv`. Set `status=approved` or `status=ready` for rows that should receive an automated response.

Preview responses:

```powershell
email-auto reply --limit 5
```

Send approved responses:

```powershell
email-auto reply --limit 5 --send --confirm-reviewed
```

## Important Files

- `.env` stores SMTP/IMAP credentials and mailbox settings. It is ignored by Git.
- `data/contacts.csv` stores your contact list. It is ignored by Git.
- `data/sent.csv` logs outreach sends.
- `data/replies.csv` stores collected replies and review status.
- `data/responses.csv` logs sent responses.
- `data/suppression.csv` stores unsubscribed or blocked addresses.
- `templates/outreach.txt` and `templates/reply.txt` control message copy.

## Dashboard

The dashboard is local-only by default at `127.0.0.1`. It provides:

- setup health and campaign statistics
- contact, sent, reply, and suppression views
- contact entry with opt-in and consent-source fields
- reply approval controls
- one-click suppression from replies
- outreach and reply template editing
- safe preview generation without sending mail

Start it with:

```powershell
email-auto dashboard
```

Use another port if needed:

```powershell
email-auto dashboard --port 8899
```

## Safety Defaults

- Contacts must have `opt_in=yes` unless you pass `--include-unverified`.
- Suppressed addresses are skipped automatically.
- Previously sent recipients are skipped unless you pass `--resend`.
- Reply collection only matches messages sent by this tool unless you pass `--all-incoming`.
- Actual outreach requires `--send --confirm-consent`.
- Actual response sends require `--send --confirm-reviewed`.
- New reply rows are not sent automatically; approve them in `data/replies.csv`.

## Documentation

- [Usage guide](docs/USAGE.md)
- [Dashboard guide](docs/DASHBOARD.md)
- [Compliance checklist](docs/COMPLIANCE.md)
- [Provider setup notes](docs/PROVIDERS.md)
- [Security policy](SECURITY.md)

## Development

Run the test suite:

```powershell
python -m unittest discover -s tests
```

Build a package:

```powershell
python -m pip install -e .[dev]
python -m build
```

## License

MIT. See [LICENSE](LICENSE).
