import json

import pytest

from scripts.export_article_5 import export_article_5, locate_page
from scripts.extract_dora import PDF


def test_locate_page_returns_the_only_matching_page():
    pages = {
        29: "(g) allocate and periodically review ...;",
        30: "(h) approve and periodically review ...;",
    }

    assert locate_page(pages[30], pages, "5(2)(h)") == 30


def test_locate_page_rejects_text_split_across_pages():
    pages = {29: "(h) approve", 30: "and periodically review"}

    with pytest.raises(ValueError, match="expected one PDF match"):
        locate_page("(h) approve and periodically review", pages, "5(2)(h)")


def test_locate_page_rejects_two_matches_on_the_same_page():
    content = "(h) approve and periodically review"
    pages = {30: f"{content} ... {content}"}

    with pytest.raises(ValueError, match="expected one PDF match"):
        locate_page(content, pages, "5(2)(h)")


@pytest.mark.skipif(
    not PDF.is_file(),
    reason="Local DORA PDF is not available",
)
def test_article_5_export_has_unique_ids_and_correct_pages(tmp_path):
    output = tmp_path / "article_5.json"
    export_article_5(output=output)
    article = json.loads(output.read_text(encoding="utf-8"))
    entries = article["entries"]

    assert article["celex_id"] == "32022R2554"
    assert article["article_number"] == 5
    assert article["pdf_pages"] == [29, 30]
    assert len(entries) == 12
    assert len({entry["id"] for entry in entries}) == 12

    expected_pages = {f"5(2)({letter})": 29 for letter in "abcdefg"}
    expected_pages.update({
        "5(2)(h)": 30,
        "5(2)(i)": 30,
        "5(2)(i)(i)": 30,
        "5(2)(i)(ii)": 30,
        "5(2)(i)(iii)": 30,
    })

    by_reference = {entry["reference"]: entry for entry in entries}
    assert {
        ref: entry["pdf_start_page"] for ref, entry in by_reference.items()
    } == expected_pages

    assert by_reference["5(2)(i)"]["id"].endswith(":point-i")
    assert by_reference["5(2)(i)(i)"]["id"].endswith(":point-i:subpoint-i")