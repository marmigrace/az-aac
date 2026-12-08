"""A cited Microsoft page changed since the document's sources were checked."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def test_reads_the_page_update_date():
    from check_guidance_changes import updated_on

    html = '<meta name="updated_at" content="2026-06-12T06:03:00Z" />'
    assert updated_on(html) == "2026-06-12"


def test_flags_only_documents_checked_before_the_change():
    from check_guidance_changes import affected

    cited = {
        "https://x/a": [("old.md", "2026-01-01"), ("new.md", "2026-12-08"), ("never.md", None)]
    }
    pages = {"https://x/a": "2026-06-12"}
    assert affected(cited, pages) == [
        ("never.md", "https://x/a", "2026-06-12", None),
        ("old.md", "https://x/a", "2026-06-12", "2026-01-01"),
    ]


def test_same_page_with_and_without_locale_is_one_source():
    from check_guidance_changes import normalise

    assert normalise("https://learn.microsoft.com/en-us/azure/x#part.") == (
        "https://learn.microsoft.com/azure/x"
    )


def test_strips_any_locale_not_only_en_us():
    from check_guidance_changes import normalise

    assert normalise("https://learn.microsoft.com/en-au/azure/x") == (
        "https://learn.microsoft.com/azure/x"
    )
