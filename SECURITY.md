# Security Policy

## Sensitive Data

This project handles mailbox credentials, contact lists, and email content. Keep `.env` and `data/*.csv` out of source control. The default `.gitignore` already excludes them.

## Reporting Issues

If you find a security issue, do not open a public issue with secrets or exploitable details. Contact the maintainer privately, or create a minimal private report with:

- affected version or commit
- steps to reproduce
- expected impact
- suggested mitigation, if known

## Supported Versions

The project is currently pre-1.0. Security fixes target the latest main branch until a formal release policy exists.
