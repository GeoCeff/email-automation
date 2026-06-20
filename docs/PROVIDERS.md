# Provider Setup Notes

Most major providers require app passwords, OAuth, or administrative approval before SMTP/IMAP automation works.

## Gmail

- Enable IMAP in Gmail settings.
- Use an app password when two-factor authentication is enabled.
- Workspace admins may restrict SMTP/IMAP access.
- Bounces usually arrive from `mailer-daemon`; collection can auto-suppress obvious failed recipients.

## Outlook / Microsoft 365

- SMTP AUTH may be disabled by default.
- Tenant policies can block basic authentication.
- App passwords may not be available for all organizations.
- Admins may need to enable authenticated SMTP for the mailbox.

## Custom Domains

- Configure SPF, DKIM, and DMARC before sending public outreach.
- Start with small limits.
- Watch bounce and complaint rates.

## Ports

Common SMTP settings:

- STARTTLS: port `587`, `SMTP_USE_TLS=false`, `SMTP_STARTTLS=true`
- SMTP over SSL: port `465`, `SMTP_USE_TLS=true`, `SMTP_STARTTLS=false`

Common IMAP setting:

- IMAP over SSL: port `993`, `IMAP_USE_SSL=true`
