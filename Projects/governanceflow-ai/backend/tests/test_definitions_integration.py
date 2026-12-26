import json

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from scripts.export_definitions import OUTPUT


@pytest.mark.skipif(
    not OUTPUT.is_file(),
    reason="Local DORA Article 3 export is not available",
)
def test_all_65_definitions_match_local_export():
    article = json.loads(OUTPUT.read_text(encoding="utf-8"))
    entries = article["definitions"]
    numbers = sorted(item["number"] for item in entries)

    assert numbers == list(range(1, 66)), "Expected numbers 1 to 65 exactly once."

    with TestClient(app) as client:
        for item in entries:
            number = item["number"]
            response = client.get(
                f"/regulations/dora/articles/3/definitions/{number}"
            )

            assert response.status_code == 200, f"Definition {number}"

            expected = {
                "id": item["id"],
                "number": number,
                "text": item["text"],
                "pdf_start_page": item["pdf_start_page"],
                "source_url": article["source_url"],
            }
            assert response.json() == expected, f"Definition {number}"

@pytest.mark.skipif(
    not OUTPUT.is_file(),
    reason="Local DORA Article 3 export is not available",
)
def test_all_65_terms_rank_their_own_definition_first():
    article = json.loads(OUTPUT.read_text(encoding="utf-8"))
    entries = article["definitions"]
    url = "/regulations/dora/articles/3/definitions"

    assert sorted(item["number"] for item in entries) == list(range(1, 66))

    with TestClient(app) as client:
        for item in entries:
            number = item["number"]
            text = item["text"]
            start = text.find("\u2018")
            end = text.find("\u2019", start + 1)

            assert 0 <= start < end, f"Missing quotes in definition {number}"
            term = text[start + 1:end].strip()
            assert term, f"Empty term in definition {number}"

            response = client.get(url, params={"q": term})
            assert response.status_code == 200, (number, term, response.status_code)

            hits = response.json()
            assert hits, f"No results for definition {number}: {term}"
            assert hits[0]["id"] == item["id"], (number, term, hits[0]["id"])
            assert hits[0]["match_type"] == "exact", (number, term)