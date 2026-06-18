from __future__ import annotations

from pathlib import Path
from typing import Iterable
import csv


def ensure_trailing_newline(path: Path) -> None:
    if not path.exists() or path.stat().st_size == 0:
        return
    with path.open("rb") as file:
        file.seek(-1, 2)
        last_byte = file.read(1)
    if last_byte not in {b"\n", b"\r"}:
        with path.open("a", encoding="utf-8", newline="") as file:
            file.write("\n")


def append_rows(path: Path, fieldnames: list[str], rows: Iterable[dict[str, str]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists() and path.stat().st_size > 0
    if exists:
        ensure_trailing_newline(path)

    count = 0
    with path.open("a", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, extrasaction="ignore")
        if not exists:
            writer.writeheader()
        for row in rows:
            writer.writerow(row)
            count += 1
    return count


def write_rows(path: Path, fieldnames: list[str], rows: Iterable[dict[str, str]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)

    count = 0
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
            count += 1
    return count


def read_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def read_fieldnames(path: Path) -> list[str]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader.fieldnames or [])


def read_values(path: Path, column: str) -> set[str]:
    return {
        row[column]
        for row in read_rows(path)
        if row.get(column)
    }


def read_matching_values(path: Path, column: str, *, status: str | None = None) -> set[str]:
    rows = read_rows(path)
    values: set[str] = set()
    for row in rows:
        if status and row.get("status") != status:
            continue
        value = row.get(column)
        if value:
            values.add(value)
    return values
