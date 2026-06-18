from __future__ import annotations

from pathlib import Path
from string import Formatter


class SafeDict(dict[str, str]):
    def __missing__(self, key: str) -> str:
        return ""


def render_template(path: Path, values: dict[str, str]) -> str:
    template = path.read_text(encoding="utf-8")
    return template.format_map(SafeDict(values))


def render_text(template: str, values: dict[str, str]) -> str:
    return template.format_map(SafeDict(values))


def template_fields(template: str) -> set[str]:
    fields: set[str] = set()
    for _, field_name, _, _ in Formatter().parse(template):
        if field_name:
            fields.add(field_name.split(".", 1)[0].split("[", 1)[0])
    return fields


def template_file_fields(path: Path) -> set[str]:
    return template_fields(path.read_text(encoding="utf-8"))


def missing_template_values(template: str, values: dict[str, str]) -> set[str]:
    return {field for field in template_fields(template) if field not in values}
