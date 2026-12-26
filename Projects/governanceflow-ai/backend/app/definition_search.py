import re


TERM_PATTERN = re.compile(
    r"^\s*\(\s*\d+\s*\)\s*[\u2018\u0027]([^\u2019\u0027]+)[\u2019\u0027]"
)
MATCH_PRIORITY = {"exact": 0, "term": 1, "text": 2}


def search_definitions(entries: list[dict], query: str) -> list[dict]:
    """Rank matches by exact term, partial term, then definition text."""
    q = " ".join(query.split()).casefold()
    if not q:
        raise ValueError("Search query must not be blank.")

    hits = []
    for item in entries:
        text = item["text"]
        match = TERM_PATTERN.match(text)
        if not match:
            raise ValueError(
                f"Could not extract term from definition {item['number']}."
            )

        term = match.group(1).strip()
        normalized_term = " ".join(term.split()).casefold()
        explanation = " ".join(text[match.end():].split()).casefold()

        if q == normalized_term:
            match_type = "exact"
        elif q in normalized_term:
            match_type = "term"
        elif q in explanation:
            match_type = "text"
        else:
            continue

        hits.append({**item, "term": term, "match_type": match_type})

    return sorted(
        hits,
        key=lambda hit: (MATCH_PRIORITY[hit["match_type"]], hit["number"]),
    )