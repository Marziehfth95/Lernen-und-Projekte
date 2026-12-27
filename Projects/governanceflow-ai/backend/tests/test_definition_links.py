import json

import pytest

from backend.app.definition_links import find_definition_links
from scripts.export_article_5 import OUTPUT as ARTICLE_5
from scripts.export_definitions import OUTPUT as ARTICLE_3


@pytest.fixture
def definitions():
    return [
        {
            "id": "32022R2554:art-3:point-19",
            "number": 19,
            "text": "(19) ‘ICT third-party service provider’ means ...",
            "pdf_start_page": 26,
        },
        {
            "id": "32022R2554:art-3:point-21",
            "number": 21,
            "text": "(21) ‘ICT services’ means ...",
            "pdf_start_page": 26,
        },
    ]


def test_links_follow_text_order_and_preserve_positions(definitions):
    text = "ICT services provided by ICT third-party service providers;"
    links = find_definition_links(text, definitions)

    assert [(link["reference"], link["match_type"]) for link in links] == [
        ("3(21)", "exact"),
        ("3(19)", "alias"),
    ]
    assert links[0]["definition_id"] == definitions[1]["id"]
    assert links[1]["definition_id"] == definitions[0]["id"]
    assert links[1]["term"] == "ICT third-party service provider"
    assert links[1]["matched_text"] == "ICT third-party service providers"

    for link in links:
        assert text[link["start"]:link["end"]] == link["matched_text"]


def test_singular_provider_is_an_exact_match(definitions):
    links = find_definition_links("ICT third-party service provider", definitions)

    assert len(links) == 1
    assert links[0]["reference"] == "3(19)"
    assert links[0]["match_type"] == "exact"


def test_repeated_terms_preserve_original_spelling(definitions):
    text = "ICT SERVICES and ICT services"
    links = find_definition_links(text, definitions)

    assert [link["matched_text"] for link in links] == [
        "ICT SERVICES",
        "ICT services",
    ]
    assert [link["start"] for link in links] == [0, 17]


@pytest.mark.parametrize("text", ["ICT servicess", "XICT services", "ICT services2"])
def test_invalid_word_boundaries_return_no_links(definitions, text):
    assert find_definition_links(text, definitions) == []


def test_unreadable_definition_reports_its_number(definitions):
    definitions[0]["text"] = "(19) Missing quotation marks"

    with pytest.raises(ValueError, match="definition 19"):
        find_definition_links("ICT services", definitions)


@pytest.mark.skipif(
    not ARTICLE_3.is_file() or not ARTICLE_5.is_file(),
    reason="Local DORA Article 3 or Article 5 export is not available",
)
def test_local_point_h_links_to_definitions_from_the_same_pdf():
    article_3 = json.loads(ARTICLE_3.read_text(encoding="utf-8"))
    article_5 = json.loads(ARTICLE_5.read_text(encoding="utf-8"))

    assert article_3["source_sha256"] == article_5["source_sha256"]

    entry = next(e for e in article_5["entries"] if e["reference"] == "5(2)(h)")
    links = find_definition_links(entry["text"], article_3["definitions"])

    assert entry["pdf_start_page"] == 30
    assert [
        (link["reference"], link["match_type"], link["pdf_start_page"])
        for link in links
    ] == [
        ("3(21)", "exact", 26),
        ("3(19)", "alias", 26),
    ]

    for link in links:
        assert entry["text"][link["start"]:link["end"]] == link["matched_text"]