import json

import pytest
from fastapi.testclient import TestClient

from backend.app import article_5
from backend.app.main import app
from scripts.export_article_5 import OUTPUT


BASE_URL = "/regulations/dora/articles/5/entries"
SOURCE_URL = "https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32022R2554"
PARAGRAPH_INTRO = "2. The management body ... shall:"
POINT_INTRO = "(i) put in place ... reporting channels ... the following:"
BASE_ID = "32022R2554:art-5:para-2:point-i"

POINT = {
    "id": BASE_ID,
    "reference": "5(2)(i)",
    "paragraph": 2,
    "point": "i",
    "subpoint": None,
    "pdf_start_page": 30,
    "text": f"{POINT_INTRO} (i) arrangements concluded ...",
}

SUBPOINT = {
    "id": f"{BASE_ID}:subpoint-i",
    "reference": "5(2)(i)(i)",
    "paragraph": 2,
    "point": "i",
    "subpoint": "i",
    "pdf_start_page": 30,
    "text": "(i) arrangements concluded ...",
}


@pytest.fixture
def data_file(tmp_path, monkeypatch):
    path = tmp_path / "article_5.json"
    monkeypatch.setattr(article_5, "OUTPUT", path)
    return path


@pytest.fixture
def client(data_file):
    with TestClient(app) as test_client:
        yield test_client


def write_article(path, entries):
    article = {
        "source_url": SOURCE_URL,
        "source_sha256": "a" * 64,
        "paragraph_2_intro": PARAGRAPH_INTRO,
        "point_i_intro": POINT_INTRO,
        "entries": entries,
    }
    path.write_text(json.dumps(article), encoding="utf-8")


@pytest.mark.parametrize(
    "entry, expected_intro",
    [(POINT, None), (SUBPOINT, POINT_INTRO)],
    ids=["letter-i", "roman-i"],
)
def test_entry_returns_correct_context(client, data_file, entry, expected_intro):
    write_article(data_file, [SUBPOINT, POINT])

    response = client.get(f"{BASE_URL}/{entry['reference']}")

    assert response.status_code == 200
    assert response.json() == {
        **entry,
        "paragraph_2_intro": PARAGRAPH_INTRO,
        "point_i_intro": expected_intro,
        "source_url": SOURCE_URL,
        "source_sha256": "a" * 64,
    }


def test_unknown_reference_returns_404(client, data_file):
    write_article(data_file, [POINT, SUBPOINT])

    response = client.get(f"{BASE_URL}/5(2)(z)")

    assert response.status_code == 404


def test_duplicate_reference_returns_500(client, data_file):
    write_article(data_file, [POINT, POINT])

    response = client.get(f"{BASE_URL}/5(2)(i)")

    assert response.status_code == 500


def test_missing_article_5_export_returns_503(client):
    response = client.get(f"{BASE_URL}/5(2)(h)")

    assert response.status_code == 503


@pytest.mark.skipif(
    not OUTPUT.is_file(),
    reason="Local DORA Article 5 export is not available",
)
def test_all_12_entries_match_local_export():
    article = json.loads(OUTPUT.read_text(encoding="utf-8"))
    entries = article["entries"]

    assert len(entries) == 12
    assert len({item["reference"] for item in entries}) == 12

    with TestClient(app) as test_client:
        for item in entries:
            ref = item["reference"]
            response = test_client.get(f"{BASE_URL}/{ref}")

            assert response.status_code == 200, ref
            assert response.json() == {
                **item,
                "paragraph_2_intro": article["paragraph_2_intro"],
                "point_i_intro": (
                    article["point_i_intro"]
                    if item["subpoint"] is not None
                    else None
                ),
                "source_url": article["source_url"],
                "source_sha256": article["source_sha256"],
            }, ref


@pytest.mark.parametrize(
    "entry, match_text, expected_intro",
    [
        (POINT, POINT_INTRO, None),
        (SUBPOINT, SUBPOINT["text"], POINT_INTRO),
    ],
    ids=["parent-intro", "subpoint-only"],
)
def test_search_returns_one_hit_with_context(
    client, data_file, entry, match_text, expected_intro
):
    write_article(data_file, [POINT, SUBPOINT])

    response = client.get(BASE_URL, params={"q": match_text})

    assert response.status_code == 200
    assert response.json() == [{
        **entry,
        "match_text": match_text,
        "paragraph_2_intro": PARAGRAPH_INTRO,
        "point_i_intro": expected_intro,
        "source_url": SOURCE_URL,
        "source_sha256": "a" * 64,
    }]


def test_article_5_search_without_matches_returns_empty_list(client, data_file):
    write_article(data_file, [POINT, SUBPOINT])

    response = client.get(BASE_URL, params={"q": "xyz-not-found"})

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("query", ["", "   ", "x" * 101])
def test_article_5_search_rejects_invalid_query_before_reading_file(client, query):
    response = client.get(BASE_URL, params={"q": query})

    assert response.status_code == 422


def test_article_5_search_without_export_returns_503(client):
    response = client.get(BASE_URL, params={"q": "material changes"})

    assert response.status_code == 503


@pytest.fixture
def definition_file(tmp_path, monkeypatch):
    path = tmp_path / "article_3.json"
    monkeypatch.setattr(article_5, "DEFINITIONS_OUTPUT", path)
    return path


def test_point_h_returns_definition_links_in_text_order(
    client, data_file, definition_file
):
    entry = {
        **POINT,
        "id": BASE_ID.removesuffix("point-i") + "point-h",
        "reference": "5(2)(h)",
        "point": "h",
        "text": "(h) ICT services provided by ICT third-party service providers;",
    }
    write_article(data_file, [entry])
    article_3 = {
        "source_sha256": "a" * 64,
        "definitions": [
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
        ],
    }
    definition_file.write_text(json.dumps(article_3), encoding="utf-8")

    response = client.get(
        f"{BASE_URL}/5(2)(h)", params={"include_definitions": True}
    )

    assert response.status_code == 200
    result = response.json()
    links = result["definition_links"]

    assert result["pdf_start_page"] == 30
    assert [(link["reference"], link["match_type"]) for link in links] == [
        ("3(21)", "exact"),
        ("3(19)", "alias"),
    ]
    for link in links:
        assert link["pdf_start_page"] == 26
        assert result["text"][link["start"]:link["end"]] == link["matched_text"]


def test_default_entry_works_without_definitions(client, data_file, definition_file):
    write_article(data_file, [POINT])

    response = client.get(f"{BASE_URL}/5(2)(i)")

    assert response.status_code == 200
    assert "definition_links" not in response.json()


@pytest.mark.parametrize("problem", ["missing-file", "different-pdf", "missing-hash"])
def test_requested_links_require_a_verified_source(
    client, data_file, definition_file, problem
):
    write_article(data_file, [POINT])
    article_3 = {"definitions": []}

    if problem == "different-pdf":
        article_3["source_sha256"] = "b" * 64

    if problem != "missing-file":
        definition_file.write_text(json.dumps(article_3), encoding="utf-8")

    response = client.get(
        f"{BASE_URL}/5(2)(i)", params={"include_definitions": True}
    )

    assert response.status_code == 503
    if problem != "missing-file":
        assert "same PDF" in response.json()["detail"]