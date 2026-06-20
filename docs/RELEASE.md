# Release Notes

## Releasing

1. Update `pyproject.toml`.
2. Update `CHANGELOG.md`.
3. Run:

```powershell
python -m compileall -q src tests
python -m unittest discover -s tests
python -m pip install -e .
```

4. Commit.
5. Tag:

```powershell
git tag -a vX.Y.Z -m "vX.Y.Z"
git push origin main --tags
```
