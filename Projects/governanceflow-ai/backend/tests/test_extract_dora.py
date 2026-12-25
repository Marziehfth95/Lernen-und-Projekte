import json

import pytest

from scripts import extract_dora
from pypdf import PdfReader
from scripts.article_parser import extract_between_headings
from hashlib import sha256
from scripts.export_dora import export_article_2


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
    assert article["pdf_pages"] == [23]
    assert "pdf_page" not in article
    assert article["official_journal_page"] == "L 333/23"

    assert text.startswith("Article 1 Subject matter 1.")
    assert "2. In relation to financial entities" in text
    assert "3. This Regulation is without prejudice" in text
    assert text.endswith("in accordance with Union law.")

    assert "(29) Regulation (EU) 2018/1725" not in text
    assert "Article 2 Scope" not in text

@pytest.mark.skipif(
    not extract_dora.PDF.is_file(),
    reason="Local DORA PDF is not available",
)
def test_extract_dora_article_2_across_pages():
    reader = PdfReader(extract_dora.PDF)
    pages = (page.extract_text() or "" for page in reader.pages)

    text, page_numbers = extract_between_headings(
        pages,
        start_heading="Article 2 Scope",
        next_heading="Article 3 Definitions",
    )

    assert page_numbers == [24, 25]
    assert text.startswith("Article 2 Scope 1. Without prejudice")
    assert "2. For the purposes of this Regulation" in text
    assert "3. This Regulation does not apply to:" in text
    assert "4. Member States may exclude" in text
    assert text.endswith("other easily accessible means.")
    assert "Official Journal of the European Union" not in text
    assert "Article 3 Definitions" not in text

@pytest.mark.skipif(
    not extract_dora.PDF.is_file(),
    reason="Local DORA PDF is not available",
)
def test_export_dora_article_2_json(tmp_path):
    output = tmp_path / "processed" / "article_2.json"
    export_article_2(output=output)

    article = json.loads(output.read_text(encoding="utf-8"))
    metadata = json.loads(extract_dora.METADATA.read_text(encoding="utf-8"))

    assert article["celex_id"] == "32022R2554"
    assert article["source_url"] == metadata["source_url"]
    assert article["source_sha256"] == sha256(
        extract_dora.PDF.read_bytes()
    ).hexdigest()
    assert article["language"] == "en"
    assert article["article_number"] == 2
    assert article["title"] == "Scope"
    assert article["pdf_pages"] == [24, 25]

    text = article["text"]
    assert text.startswith("Article 2 Scope 1. Without prejudice")
    assert "4. Member States may exclude" in text
    assert text.endswith("other easily accessible means.")
    assert "Article 3 Definitions" not in text