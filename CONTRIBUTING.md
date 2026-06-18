# Contributing

Thanks for helping improve Auto Response Email.

## Local Setup

```powershell
python -m pip install -e .[dev]
python -m unittest discover -s tests
```

## Guidelines

- Keep real sending behind explicit confirmation flags.
- Do not add telemetry or remote services by default.
- Avoid logging credentials, message bodies in errors, or full contact lists.
- Add tests for safety behavior, parsing, and CLI changes.
- Keep provider-specific behavior documented in `docs/PROVIDERS.md`.

## Pull Requests

Include:

- what changed
- why it changed
- how it was tested
- any migration notes for CSV columns or environment variables
