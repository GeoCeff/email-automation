# FAQ

## Does this send email automatically?

Only when you run a send command with explicit confirmation flags. The dashboard previews and reviews; it does not send by itself.

## Is this a bulk spam tool?

No. It is built around opt-in contacts, suppression lists, unsubscribe handling, and review gates.

## Where is data stored?

Local CSV files in `data/`, plus `data/app.sqlite3` for dashboard users and schedules.

## Can I use Gmail or Outlook?

Usually yes, but both may require app passwords, IMAP settings, or admin changes. See [provider setup notes](PROVIDERS.md).

## Does AI write replies?

Only if you run `email-auto draft`. Without API settings it writes a safe fallback draft. Drafts are still review-gated before sending.

## Can I host the dashboard publicly?

Not recommended. It is designed for local use on `127.0.0.1`.
