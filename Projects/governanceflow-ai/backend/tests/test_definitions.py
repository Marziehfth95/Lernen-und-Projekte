import json

import pytest
from fastapi.testclient import TestClient

from backend.app import definitions
from backend.app.main import app


BASE_URL = "/regulations/dora/articles/3/definitions"
SOURCE_URL = "https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32022R2554"

ENTRY = {
    "id": "32022R2554:art-3:point-34",
    "number": 34,
    "pdf_start_page": 27,
    "text": (
        "(34) ‘small and non-interconnected investment firm’ means an "
        "investment firm that meets the conditions laid out in Article "
        "12(1) of Regulation (EU) 2019/2033 of the European Parliament "
        "and of the Council (33);"
    ),
}


@pytest.fixture
def data_file(tmp_path, monkeypatch):
    path = tmp_path / "article_3.json"
    monkeypatch.setattr(definitions, "OUTPUT", path)
    return path


@pytest.fixture
def client(data_file):
    with TestClient(app) as test_client:
        yield test_client


def write_article(path, entries):
    article = {"source_url": SOURCE_URL, "definitions": entries}
    path.write_text(json.dumps(article, ensure_ascii=False), encoding="utf-8")


def test_get_definition_with_source(client, data_file):
    write_article(data_file, [ENTRY])

    response = client.get(f"{BASE_URL}/34")

    assert response.status_code == 200
    assert response.json() == {**ENTRY, "source_url": SOURCE_URL}


def test_unknown_definition_returns_404(client, data_file):
    write_article(data_file, [ENTRY])

    response = client.get(f"{BASE_URL}/66")

    assert response.status_code == 404
    assert response.json()["detail"] == "Definition 66 not found."


def test_zero_is_rejected_before_reading_file(client):
    response = client.get(f"{BASE_URL}/0")

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["path", "number"]


def test_missing_export_returns_503(client):
    response = client.get(f"{BASE_URL}/34")

    assert response.status_code == 503


def test_duplicate_definition_returns_500(client, data_file):
    write_article(data_file, [ENTRY, ENTRY])

    response = client.get(f"{BASE_URL}/34")

    assert response.status_code == 500
    assert response.json()["detail"] == "Duplicate entries found for definition 34."


def test_search_returns_ranked_results_with_source(client, data_file):
    write_article(data_file, [
        {
            "id": "32022R2554:art-3:point-18",
            "number": 18,
            "pdf_start_page": 26,
            "text": "(18) ‘ICT third-party risk’ means an ICT risk that may arise",
        },
        {
            "id": "32022R2554:art-3:point-5",
            "number": 5,
            "pdf_start_page": 25,
            "text": "(5) ‘ICT risk’ means any reasonably identifiable circumstance",
        },
    ])

    response = client.get(BASE_URL, params={"q": "ICT risk"})

    assert response.status_code == 200
    hits = response.json()
    assert [(hit["number"], hit["term"], hit["match_type"]) for hit in hits] == [
        (5, "ICT risk", "exact"),
        (18, "ICT third-party risk", "text"),
    ]
    assert [hit["pdf_start_page"] for hit in hits] == [25, 26]
    assert all(hit["source_url"] == SOURCE_URL for hit in hits)


def test_search_without_matches_returns_empty_list(client, data_file):
    write_article(data_file, [ENTRY])

    response = client.get(BASE_URL, params={"q": "xyz-not-found"})

    assert response.status_code == 200
    assert response.json() == []


def test_search_rejects_whitespace_before_reading_file(client):
    response = client.get(BASE_URL, params={"q": "   "})

    assert response.status_code == 422


def test_search_without_export_returns_503(client):
    response = client.get(BASE_URL, params={"q": "ICT risk"})

    assert response.status_code == 503

