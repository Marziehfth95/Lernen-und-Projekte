import pytest

from scripts.article_parser import extract_between_headings

from scripts.article_parser import extract_article_3


def test_article_stops_before_next_heading_across_pages():
    pages = [
        "Article 2\nScope\n1. Without prejudice to paragraphs 3 and 4,",
        "4. Member States may exclude",
        "Article 3\nDefinitions",
    ]

    text, page_numbers = extract_between_headings(
        pages,
        start_heading="Article 2 Scope",
        next_heading="Article 3 Definitions",
    )

    assert page_numbers == [1, 2]
    assert text.startswith("Article 2 Scope 1. Without prejudice")
    assert text.endswith("4. Member States may exclude")
    assert "Article 3" not in text


def test_missing_next_heading_raises_error():
    pages = ["Article 2\nScope\n1. Without prejudice to paragraphs 3 and 4,"]

    with pytest.raises(ValueError, match="Next heading not found"):
        extract_between_headings(
            pages,
            start_heading="Article 2 Scope",
            next_heading="Article 3 Definitions",
        )

def test_article_3_keeps_definition_34_but_removes_footnote_34():
    definition_34 = "(34) ‘small and non-interconnected investment firm’"
    definition_65 = "(65) ‘public authority’"
    footnote_34 = "(34) Directive (EU) 2016/97"

    pages = [
        f"Article 3\nDefinitions\n{definition_34}",
        f"{definition_65}\n{footnote_34}",
        "Article 4\nProportionality principle",
    ]

    text, page_numbers = extract_article_3(pages)

    assert definition_34 in text
    assert definition_65 in text
    assert footnote_34 not in text
    assert page_numbers == [1, 2]