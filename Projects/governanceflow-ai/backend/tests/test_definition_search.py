import pytest

from backend.app.definition_search import search_definitions


ENTRIES = [
    {
        "number": 18,
        "pdf_start_page": 26,
        "text": "(18) ‘ICT third-party risk’ means an ICT risk that may arise",
    },
    {
        "number": 5,
        "pdf_start_page": 25,
        "text": "(5) ‘ICT risk’ means any reasonably identifiable circumstance",
    },
]


def test_exact_term_ranks_before_mention():
    hits = search_definitions(ENTRIES, "  iCt   RiSk  ")

    assert [(hit["number"], hit["term"], hit["match_type"]) for hit in hits] == [
        (5, "ICT risk", "exact"),
        (18, "ICT third-party risk", "text"),
    ]
    assert hits[0]["pdf_start_page"] == 25


def test_partial_terms_are_sorted_by_number():
    hits = search_definitions(ENTRIES, "risk")

    assert [(hit["number"], hit["match_type"]) for hit in hits] == [
        (5, "term"),
        (18, "term"),
    ]


def test_unknown_query_returns_empty_list():
    assert search_definitions(ENTRIES, "xyz-not-found") == []


def test_blank_query_is_rejected():
    with pytest.raises(ValueError, match="must not be blank"):
        search_definitions(ENTRIES, "   ")