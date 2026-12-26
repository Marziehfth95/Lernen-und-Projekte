import pytest
from pypdf import PdfReader

from scripts.article_5_structure import parse_article_5
from scripts.article_parser import extract_article_5
from scripts.extract_dora import PDF


# Shortened excerpts for testing the structure, not the full legal text.
ARTICLE = (
    "Article 5 Governance and organisation "
    "1. Financial entities shall ... in accordance with Article 6(4), ... "
    "2. The management body ... shall: "
    "(a) bear the ultimate responsibility ...; "
    "(b) put in place policies ...; "
    "(c) set clear roles and responsibilities ...; "
    "(d) bear the overall responsibility ... Article 6(8), point (b); "
    "(e) approve, oversee and periodically review ... Article 11(1) and (3); "
    "(f) approve and periodically review ...; "
    "(g) allocate and periodically review ... Article 13(6), ...; "
    "(h) approve and periodically review ...; "
    "(i) put in place ... reporting channels ... the following: "
    "(i) arrangements concluded with ICT third-party service providers, "
    "(ii) any relevant planned material changes, "
    "(iii) the potential impact of such changes. "
    "3. Financial entities, other than microenterprises, shall ... "
    "4. Members of the management body ... "
)


def test_references_stay_in_their_original_sections():
    article = parse_article_5(ARTICLE)
    points = article["points"]

    assert "Article 6(4)" in article["paragraphs"]["1."]
    assert points["(b)"].startswith("(b) put in place policies")
    assert points["(d)"].endswith("Article 6(8), point (b);")
    assert "Article 11(1) and (3)" in points["(e)"]
    assert "Article 13(6)" in points["(g)"]


def test_letter_i_and_roman_i_are_separate():
    article = parse_article_5(ARTICLE)

    assert article["point_i_intro"].startswith("(i) put in place")
    assert article["point_i_intro"].endswith("the following:")
    assert list(article["subpoints"]) == ["(i)", "(ii)", "(iii)"]
    assert article["subpoints"]["(i)"].startswith("(i) arrangements concluded")


def test_reference_cannot_replace_missing_point_b():
    incomplete = ARTICLE.replace("(b) put in place policies ...; ", "")
    assert "point (b);" in incomplete

    with pytest.raises(ValueError, match="Expected"):
        parse_article_5(incomplete)


@pytest.mark.skipif(
    not PDF.is_file(),
    reason="Local DORA PDF is not available",
)
def test_local_article_5_reconstructs_all_three_levels():
    reader = PdfReader(PDF)
    pages = (page.extract_text() or "" for page in reader.pages)
    text, numbers = extract_article_5(pages)
    article = parse_article_5(text)

    paragraphs = article["paragraphs"]
    points = article["points"]
    subpoints = article["subpoints"]

    assert numbers == [29, 30]
    assert "Article 6(8), point (b);" in points["(d)"]
    assert "Article 11(1) and (3)" in points["(e)"]
    assert "Article 13(6)" in points["(g)"]

    assert " ".join([article["heading"], *paragraphs.values()]) == text
    assert " ".join([article["paragraph_2_intro"], *points.values()]) == paragraphs["2."]
    assert " ".join([article["point_i_intro"], *subpoints.values()]) == points["(i)"]