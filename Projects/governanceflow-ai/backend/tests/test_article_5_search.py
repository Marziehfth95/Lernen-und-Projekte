import json

import pytest

from backend.app.article_5_search import search_article_5
from scripts.export_article_5 import OUTPUT


CASES = [
    (
        "ICT third-party service providers",
        ["5(2)(h)", "5(2)(i)(i)", "5(2)(i)(ii)"],
    ),
    ("reporting channels", ["5(2)(i)"]),
    ("material changes", ["5(2)(i)(ii)"]),
    ("  MaTeRiAl   CHANGES  ", ["5(2)(i)(ii)"]),
]


@pytest.fixture
def article():
    # Shortened excerpts that preserve the parent-child structure.
    intro = "(i) put in place ... reporting channels ... the following:"
    first = "(i) arrangements concluded with ICT third-party service providers,"
    second = "(ii) any relevant planned material changes regarding the ICT third-party service providers,"
    third = "(iii) the potential impact of such changes."

    return {
        "point_i_intro": intro,
        "entries": [
            {
                "reference": "5(2)(h)",
                "point": "h",
                "subpoint": None,
                "text": "(h) approve ... ICT third-party service providers;",
            },
            {
                "reference": "5(2)(i)",
                "point": "i",
                "subpoint": None,
                "text": " ".join([intro, first, second, third]),
            },
            {
                "reference": "5(2)(i)(i)",
                "point": "i",
                "subpoint": "i",
                "text": first,
            },
            {
                "reference": "5(2)(i)(ii)",
                "point": "i",
                "subpoint": "ii",
                "text": second,
            },
            {
                "reference": "5(2)(i)(iii)",
                "point": "i",
                "subpoint": "iii",
                "text": third,
            },
        ],
    }


@pytest.mark.parametrize("query, expected", CASES)
def test_search_returns_expected_references(article, query, expected):
    hits = search_article_5(article, query)

    assert [hit["reference"] for hit in hits] == expected


def test_parent_match_preserves_full_text_without_mutating_export(article):
    parent = article["entries"][1]
    original_text = parent["text"]

    hit = search_article_5(article, "reporting channels")[0]

    assert hit["match_text"] == article["point_i_intro"]
    assert "material changes" not in hit["match_text"].casefold()
    assert "material changes" in hit["text"].casefold()
    assert hit["text"] == original_text
    assert parent["text"] == original_text
    assert "match_text" not in parent


def test_unknown_query_returns_empty_list(article):
    assert search_article_5(article, "xyz-not-found") == []


def test_blank_query_is_rejected(article):
    with pytest.raises(ValueError, match="must not be blank"):
        search_article_5(article, "   ")


@pytest.mark.skipif(
    not OUTPUT.is_file(),
    reason="Local DORA Article 5 export is not available",
)
def test_search_matches_local_article_5_export():
    article = json.loads(OUTPUT.read_text(encoding="utf-8"))

    for query, expected in CASES:
        hits = search_article_5(article, query)
        refs = [hit["reference"] for hit in hits]

        assert refs == expected, (query, expected, refs)
        assert all(hit["pdf_start_page"] == 30 for hit in hits), query