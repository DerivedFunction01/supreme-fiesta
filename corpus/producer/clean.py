"""Filing cleaning: the published package's normalize call. The
producer carries no cleaning composition of its own and no second
cleaner is authored; cleaning correctness is the package's own test
burden. The dependency is imported at call time."""

from __future__ import annotations


def _normalize():
    try:
        from edgar_sec.engine.document.html.cleaner import CleaningOptions
        from edgar_sec.engine.document.html.normalizer import (
            normalize_html_document,
        )
    except ImportError as exc:
        raise RuntimeError(
            "corpus cleaning requires the published dependency "
            "(the pin stands in pyproject.toml)"
        ) from exc
    return CleaningOptions, normalize_html_document


def clean_to_text(raw):
    """One filing document's bytes to its cleaned text, through the
    package's normalize call with this consumer's options."""
    CleaningOptions, normalize_html_document = _normalize()
    html = raw.decode("utf-8", errors="replace")
    raw = None
    cleaned = str(
        normalize_html_document(
            html,
            options=CleaningOptions(
                build_table_geometry=False,
                reflow_cosmetics=False,
                strip_attributes=False,
                strip_non_displaying=True,
            ),
        )
    )
    html = None
    return cleaned
