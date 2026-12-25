from collections.abc import Iterable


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