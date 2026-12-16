"""Enforced templates: scorecard, per-round Slack messages, outputs.

Slack link rule (CONFIRMED 2026-10-06): page/search URLs MUST go out as Slack
mrkdwn ``<url|label>``. Bare URLs that carry ``[]`` in param names (Apollo's
``organizationIndustryTagIds[]=`` and friends) are truncated by Slack's
autolinker — the link drops everything from the first ``[``. The mrkdwn wrap
carries the full URL (brackets, ``#`` fragment, all params) intact, so it is
the only safe form. Every function here that touches Slack does this wrapping.
"""
from __future__ import annotations

import re

_PAGE_RE = re.compile(r"[?&]page=(\d+)")


def slack_link(url: str, label: str) -> str:
    """Slack mrkdwn ``<url|label>`` — the ONLY Slack-safe form for a search URL.

    Bare URLs with ``[]`` params truncate; this wrap does not. ``label`` is the
    clickable text shown to the AM (e.g. "Page 1", "Corrected URL").
    """
    return f"<{url}|{label}>"


def _page_label(url: str, idx: int) -> str:
    m = _PAGE_RE.search(url)
    if m:
        return f"Page {m.group(1)}"
    return f"Link {idx}"


def _wrap(urls):
    """Normalise urls (str | list[str] | list[(label, url)]) -> mrkdwn links.

    A ``(label, url)`` tuple carries an explicit label (int page number becomes
    "Page N"); a bare string gets a label derived from its ``page=`` param, or
    "Link N" as a fallback.
    """
    if isinstance(urls, str):
        urls = [urls]
    links = []
    for i, item in enumerate(urls, 1):
        if isinstance(item, (tuple, list)) and len(item) == 2:
            label, url = item
            if isinstance(label, int):
                label = f"Page {label}"
            links.append(slack_link(url, str(label)))
        else:
            links.append(slack_link(item, _page_label(item, i)))
    return links


def scorecard(segment, sampled, examples, verdict):
    """Scorecard: segment -> n/25 -> named examples -> fit/partial/miss."""
    if verdict not in ("fit", "partial", "miss"):
        raise ValueError(f"verdict must be fit/partial/miss, got {verdict!r}")
    return (
        f"Segment: {segment}\n"
        f"Sampled: {sampled} of 25\n"
        f"Named examples: {examples}\n"
        f"Verdict: {verdict}"
    )


HOW_TO_SAMPLE = (
    "Click each link, then Select All on the page (Ctrl/Cmd+A) and paste it "
    "back here. Repeat for every link. The page shows the result count, so the "
    "paste gives me the count too \u2014 no separate count reply needed."
)


def slack_page_ask(urls) -> str:
    """The ONLY message shape for asking the AM to sample pages.

    One message, every page URL at once, brief instruction at the top. The AM
    clicks each, Select-Alls, pastes back \u2014 the count comes from the paste.
    URLs are emitted as Slack mrkdwn ``<url|Page N>`` so ``[]`` params survive.
    Pass ``paging.build_page_links(...)`` output (``(page, url)`` tuples) to get
    correct "Page N" labels.
    """
    links = "\n".join(_wrap(urls))
    return f"{HOW_TO_SAMPLE}\n\n{links}"


def slack_fix_message(fix_table: str, urls, page_links) -> str:
    """The ONLY message shape for a round result: fix table + URL + page links.

    Both the corrected URL and the sample pages are emitted as Slack mrkdwn
    ``<url|label>``. ``page_links`` may be a list of strings or ``(page, url)``
    tuples (from ``paging.build_page_links``).
    """
    if isinstance(urls, str):
        corrected = slack_link(urls, "Corrected URL")
    else:
        corrected = "\n".join(
            slack_link(u, f"Corrected URL {i}") for i, u in enumerate(urls, 1)
        )
    pages = "\n".join(_wrap(page_links))
    return (
        f"**Fix table**\n{fix_table}\n\n"
        f"**Corrected URL**\n{corrected}\n\n"
        f"**Sample pages**\n{pages}"
    )


CRITERIA_SHEET_HEADER = [
    "id", "tool", "vertical", "geography", "headcount", "industry_codes",
    "titles", "other_criteria", "count", "status", "url",
]


CLEANUP_CHECKLIST = [
    "Dedupe to one contact per company (manual — neither tool enforces it)",
    "Drop non-buyer titles",
    "Drop blank records",
    "Add `vertical` and `headcount` columns",
    "Tag non-English rows",
]


def criteria_row(values: dict) -> str:
    """Render a criteria-sheet row, blank-filling missing columns."""
    return "\t".join(str(values.get(col, "")) for col in CRITERIA_SHEET_HEADER)
