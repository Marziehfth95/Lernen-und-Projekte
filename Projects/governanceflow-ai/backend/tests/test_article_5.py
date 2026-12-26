import pytest
from pypdf import PdfReader

from scripts.article_parser import extract_article_5
from scripts.extract_dora import PDF


def test_article_5_keeps_page_transition_and_excludes_section_ii():
    pages = [
        (
            "Article 5\nGovernance and organisation\n"
            "1. Financial entities shall have in place ...\n"
            "and ICT skills for all staff;\n"
            "EN Official Journal of the European Union 27.12.2022 L 333/29"
        ),
        (
            "(h) approve and periodically review ...\n"
            "commensurate to the ICT risk being managed.\n"
            "Section II\nArticle 6\nICT risk management framework"
        ),
    ]

    text, page_numbers = extract_article_5(pages)

    assert page_numbers == [1, 2]
    assert text.startswith("Article 5 Governance and organisation 1.")
    assert "all staff; (h) approve" in text
    assert "Official Journal of the European Union" not in text
    assert "L 333/29" not in text
    assert text.endswith("commensurate to the ICT risk being managed.")


@pytest.mark.skipif(
    not PDF.is_file(),
    reason="Local DORA PDF is not available",
)
def test_article_5_boundaries_in_local_pdf():
    reader = PdfReader(PDF)
    pages = (page.extract_text() or "" for page in reader.pages)

    text, page_numbers = extract_article_5(pages)

    assert page_numbers == [29, 30]
    assert text.startswith(
        "Article 5 Governance and organisation 1. Financial entities shall"
    )
    assert "all staff; (h) approve and periodically review" in text
    assert "Official Journal of the European Union" not in text
    assert "L 333/29" not in text
    assert "Section II" not in text
    assert "Article 6 ICT risk management framework" not in text
    assert text.endswith("commensurate to the ICT risk being managed.")