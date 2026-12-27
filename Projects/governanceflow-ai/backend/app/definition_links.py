import re


TERM_PATTERN = re.compile(
    r"^\s*\(\s*\d+\s*\)\s*[\u2018\u0027]([^\u2019\u0027]+)[\u2019\u0027]"
)

ALIASES = {
    "ict third-party service provider": ["ICT third-party service providers"],
}


def find_definition_links(text: str, definitions: list[dict]) -> list[dict]:
    """Find Article 3 terms and preserve their positions in the input text."""
    links = []

    for item in definitions:
        match = TERM_PATTERN.match(item["text"])
        if not match:
            raise ValueError(f"Cannot read term from definition {item['number']}.")

        term = match.group(1).strip()
        variants = [term, *ALIASES.get(term.casefold(), [])]

        for variant in variants:
            pattern = rf"(?<!\w){re.escape(variant)}(?!\w)"
            for hit in re.finditer(pattern, text, re.IGNORECASE):
                links.append({
                    "definition_id": item["id"],
                    "reference": f"3({item['number']})",
                    "term": term,
                    "matched_text": hit.group(),
                    "match_type": "exact" if variant == term else "alias",
                    "start": hit.start(),
                    "end": hit.end(),
                    "pdf_start_page": item["pdf_start_page"],
                })

    return sorted(links, key=lambda link: link["start"])