from __future__ import annotations

from pathlib import Path


ENV_EXAMPLE = """# Copy this file to .env and fill in the values for your mailbox.
#
# Gmail and Outlook usually require an app password or provider-specific setup.
# Use a dedicated sending mailbox when possible.

SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USERNAME=you@example.com
SMTP_PASSWORD=replace-me
SMTP_FROM=You <you@example.com>
SENDER_NAME=You
SMTP_USE_TLS=false
SMTP_STARTTLS=true
SMTP_TIMEOUT=30
LIST_UNSUBSCRIBE=unsubscribe@example.com

IMAP_HOST=imap.example.com
IMAP_PORT=993
IMAP_USERNAME=you@example.com
IMAP_PASSWORD=replace-me
IMAP_USE_SSL=true
IMAP_TIMEOUT=30

REPLY_TO=you@example.com
UNSUBSCRIBE_TEXT=Reply with "unsubscribe" and I will not email you again.

# Optional OpenAI-compatible chat completions endpoint for email-auto draft.
AUTO_REPLY_API_URL=
AUTO_REPLY_API_KEY=
AUTO_REPLY_MODEL=gpt-4.1-mini
"""

CONTACTS_EXAMPLE = """email,first_name,last_name,company,opt_in,consent_source,notes
alex@example.com,Alex,Rivera,Example Co,yes,Met at conference,Asked for a follow-up
sam@example.com,Sam,Chen,Northstar Labs,yes,Website signup,Requested product details
"""

OUTREACH_TEMPLATE = """Hi {first_name},

I hope you are doing well. I am reaching out because I thought this might be useful for {company}.

Would you be open to a quick reply if this is relevant?

Best,
{sender_name}

Reason for contact: {consent_source}
{unsubscribe_text}
"""

REPLY_TEMPLATE = """Hi {name},

Thanks for getting back to me.

I saw your note about "{subject}". I will follow up with the right details shortly.

Best,
{sender_name}
"""

DEFAULT_FILES = {
    Path(".env"): ENV_EXAMPLE,
    Path("data/contacts.csv"): CONTACTS_EXAMPLE,
    Path("templates/outreach.txt"): OUTREACH_TEMPLATE,
    Path("templates/reply.txt"): REPLY_TEMPLATE,
}
