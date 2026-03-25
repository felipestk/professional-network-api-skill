#!/usr/bin/env python3
"""Search people from a LinkedIn search URL.

Note:
- The example input for this skill is a regular LinkedIn people-search URL.
- Do not assume Sales Navigator URLs are supported unless the provider documents that.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from urllib.parse import urlparse

from common import RequestContext, ValidationError, ensure_nonempty, post_json, run_endpoint, success_payload

ENDPOINT = "/search-people-by-url"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Search people by passing a LinkedIn people-search URL to the provider."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--url", help="LinkedIn people-search URL.")
    group.add_argument("--url-file", help="Path to a file containing the LinkedIn search URL.")
    return parser


def load_url(args: argparse.Namespace) -> str:
    if args.url:
        return ensure_nonempty(args.url, "url")
    path = Path(ensure_nonempty(args.url_file, "url-file")).expanduser()
    try:
        return ensure_nonempty(path.read_text(encoding="utf-8").strip(), "url-file contents")
    except OSError as exc:
        raise ValidationError(f"Unable to read url-file: {path}") from exc


def validate_linkedin_search_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValidationError("url must start with http:// or https://")

    host = (parsed.netloc or "").lower()
    if "linkedin.com" not in host:
        raise ValidationError("url must point to a linkedin.com domain")

    path = parsed.path or ""
    if "/search/results/people" not in path:
        raise ValidationError(
            "url must look like a LinkedIn people-search URL, such as /search/results/people/..."
        )

    return url


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    raw_url = load_url(args)
    validated_url = validate_linkedin_search_url(raw_url)
    input_data = {"url": validated_url}
    ctx = RequestContext(endpoint=ENDPOINT, input_data=input_data)

    def _execute():
        data = post_json(ENDPOINT, body=input_data)
        return success_payload(ENDPOINT, input_data, data)

    return run_endpoint(_execute, ctx)


if __name__ == "__main__":
    raise SystemExit(main())
