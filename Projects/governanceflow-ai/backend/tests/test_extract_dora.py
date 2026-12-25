import json

import pytest

from scripts import extract_dora


@pytest.mark.skipif(
    not extract_dora.PDF.is_file(),
    reason="Local DORA PDF is not available",
)
def test_extract_dora_article_1(tmp_path, monkeypatch):
    output = tmp_path / "article_1.json"
    monkeypatch.setattr(extract_dora, "OUTPUT", output)

    extract_dora.extract_article_1()

    article = json.loads(output.read_text(encoding="utf-8"))
    text = article["text"]

    assert article["celex_id"] == "32022R2554"
    assert article["article_number"] == 1
    assert article["pdf_page"] == 23
    assert article["official_journal_page"] == "L 333/23"

    assert text.startswith("Article 1 Subject matter 1.")
    assert "2. In relation to financial entities" in text
    assert "3. This Regulation is without prejudice" in text
    assert text.endswith("in accordance with Union law.")

    assert "(29) Regulation (EU) 2018/1725" not in text
    assert "Article 2 Scope" not in text