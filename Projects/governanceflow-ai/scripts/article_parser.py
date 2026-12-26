from collections.abc import Iterable
import re


def extract_between_headings(
    pages: Iterable[str],
    start_heading: str,
    next_heading: str,
) -> tuple[str, list[int]]:
    """Extract text from one heading up to, but not including, the next."""
    parts = []
    page_numbers = []
    started = False

    for number, page_text in enumerate(pages, start=1):
        lines = [
            line.strip()
            for line in page_text.splitlines()
            if "Official Journal of the European Union" not in line
        ]
        text = " ".join(" ".join(lines).split())

        if not started:
            _, heading, rest = text.partition(start_heading)
            if not heading:
                continue
            text = heading + rest
            started = True

        content, boundary, _ = text.partition(next_heading)

        if content.strip():
            parts.append(content.strip())
            page_numbers.append(number)

        if boundary:
            return " ".join(parts), page_numbers

    if not started:
        raise ValueError(f"Start heading not found: {start_heading}")

    raise ValueError(f"Next heading not found: {next_heading}")

FOOTNOTE_START = re.compile(
    r"\(\s*\d+\s*\)\s*(?:Directive|Regulation|OJ)\b"
)


def extract_article_3(pages: Iterable[str]) -> tuple[str, list[int]]:
    """Extract DORA Article 3 without the footnote blocks at page ends."""
    body_pages = (
        FOOTNOTE_START.split(page, maxsplit=1)[0]
        for page in pages
    )

    return extract_between_headings(
        body_pages,
        start_heading="Article 3 Definitions",
        next_heading="Article 4 Proportionality principle",
    )

def extract_article_5(pages: Iterable[str]) -> tuple[str, list[int]]:
    """Extract DORA Article 5 up to the start of Section II."""
    return extract_between_headings(
        pages,
        start_heading="Article 5 Governance and organisation",
        next_heading="Section II Article 6 ICT risk management framework",
    )