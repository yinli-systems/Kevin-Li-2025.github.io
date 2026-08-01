#!/usr/bin/env python3
"""Deterministic checks for the dependency-free portfolio site."""

from __future__ import annotations

import json
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse


ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"


class SiteParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.hrefs: list[str] = []
        self.local_sources: list[str] = []
        self.json_ld: list[str] = []
        self.h1_count = 0
        self.html_lang = ""
        self.meta_names: set[str] = set()
        self.missing_alt = 0
        self._json_ld_chunks: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if identifier := values.get("id"):
            self.ids.append(identifier)
        if tag == "html":
            self.html_lang = values.get("lang", "") or ""
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "a" and values.get("href"):
            self.hrefs.append(values["href"] or "")
        elif tag == "img":
            if not values.get("alt"):
                self.missing_alt += 1
            if values.get("src"):
                self.local_sources.append(values["src"] or "")
        elif tag == "link" and values.get("href"):
            self.local_sources.append(values["href"] or "")
        elif tag == "meta" and values.get("name"):
            self.meta_names.add(values["name"] or "")
        elif tag == "script" and values.get("type") == "application/ld+json":
            self._json_ld_chunks = []

    def handle_data(self, data: str) -> None:
        if self._json_ld_chunks is not None:
            self._json_ld_chunks.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._json_ld_chunks is not None:
            self.json_ld.append("".join(self._json_ld_chunks))
            self._json_ld_chunks = None


def local_path(url: str) -> Path | None:
    parsed = urlparse(url)
    if parsed.scheme or parsed.netloc or url.startswith(("mailto:", "tel:", "data:")):
        return None
    path = unquote(parsed.path)
    if not path:
        return None
    candidate = (ROOT / path.lstrip("/")).resolve()
    try:
        candidate.relative_to(ROOT.resolve())
    except ValueError:
        raise ValueError(f"local URL escapes repository root: {url}") from None
    return candidate


def check_site() -> list[str]:
    parser = SiteParser()
    parser.feed(INDEX.read_text(encoding="utf-8"))
    errors: list[str] = []

    duplicates = sorted(name for name, count in Counter(parser.ids).items() if count > 1)
    if duplicates:
        errors.append(f"duplicate id attributes: {', '.join(duplicates)}")
    known_ids = set(parser.ids)
    for href in parser.hrefs:
        parsed = urlparse(href)
        if not parsed.scheme and not parsed.netloc and parsed.fragment:
            target = unquote(parsed.fragment)
            if target not in known_ids:
                errors.append(f"fragment target does not exist: {href}")
        try:
            candidate = local_path(href)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        if candidate is not None and not candidate.exists():
            errors.append(f"local link does not exist: {href}")

    for source in parser.local_sources:
        try:
            candidate = local_path(source)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        if candidate is not None and not candidate.exists():
            errors.append(f"local asset does not exist: {source}")

    if not parser.html_lang:
        errors.append("html element is missing a lang attribute")
    if parser.h1_count != 1:
        errors.append(f"expected exactly one h1, found {parser.h1_count}")
    if parser.missing_alt:
        errors.append(f"{parser.missing_alt} image(s) are missing non-empty alt text")
    for required_meta in ("description", "viewport"):
        if required_meta not in parser.meta_names:
            errors.append(f"missing meta name={required_meta!r}")
    if not parser.json_ld:
        errors.append("missing application/ld+json metadata")
    for index, payload in enumerate(parser.json_ld, start=1):
        try:
            json.loads(payload)
        except json.JSONDecodeError as exc:
            errors.append(f"JSON-LD block {index} is invalid: {exc}")

    return errors


def main() -> int:
    errors = check_site()
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("site checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
