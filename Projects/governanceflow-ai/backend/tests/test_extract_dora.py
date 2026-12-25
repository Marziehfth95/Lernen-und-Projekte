import json

import pytest

from scripts import extract_dora
from pypdf import PdfReader
from scripts.article_parser import extract_between_headings
from hashlib import sha256
from scripts.export_dora import export_article_2

import re
from scripts.article_parser import extract_article_3

from scripts.export_definitions import export_definitions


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

@pytest.mark.skipif(
    not extract_dora.PDF.is_file(),
    reason="Local DORA PDF is not available",
)
def test_article_3_keeps_all_definitions_without_footnotes():
    reader = PdfReader(extract_dora.PDF)
    pages = (page.extract_text() or "" for page in reader.pages)

    text, page_numbers = extract_article_3(pages)

    numbers = re.findall(r"\(\s*(\d+)\s*\)\s*['\u2018\u2019]", text)

    assert page_numbers == [25, 26, 27, 28]
    assert [int(n) for n in numbers] == list(range(1, 66))
    assert text.startswith("Article 3 Definitions")
    assert "Article 4 Proportionality principle" not in text
    assert "Official Journal of the European Union" not in text
    assert "(31) Directive 2009/65/EC" not in text
    assert "(34) Directive (EU) 2016/97" not in text

@pytest.mark.skipif(
    not extract_dora.PDF.is_file(),
    reason="Local DORA PDF is not available",
)
def test_export_article_3_definition_ids_and_pages(tmp_path):
    output = tmp_path / "article_3.json"
    export_definitions(output=output)

    article = json.loads(output.read_text(encoding="utf-8"))
    definitions = article["definitions"]

    assert article["celex_id"] == "32022R2554"
    assert article["article_number"] == 3
    assert article["pdf_pages"] == [25, 26, 27, 28]
    assert len(definitions) == 65

    ids = [item["id"] for item in definitions]
    assert len(set(ids)) == 65

    for number, item in enumerate(definitions, start=1):
        assert item["number"] == number
        assert item["id"] == f"32022R2554:art-3:point-{number}"
        assert item["text"].strip()

        if number <= 14:
            expected_page = 25
        elif number <= 29:
            expected_page = 26
        elif number <= 48:
            expected_page = 27
        else:
            expected_page = 28

        assert item["pdf_start_page"] == expected_page, (
            f"Definition {number}: expected page {expected_page}, "
            f"got {item['pdf_start_page']}"
        )