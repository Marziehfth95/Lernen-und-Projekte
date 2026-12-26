def search_article_5(article: dict, query: str) -> list[dict]:
    """Search each entry without counting nested text twice."""
    q = " ".join(query.split()).casefold()
    if not q:
        raise ValueError("Search query must not be blank.")

    hits = []
    for entry in article["entries"]:
        if entry["point"] == "i" and entry["subpoint"] is None:
            search_text = article["point_i_intro"]
        else:
            search_text = entry["text"]

        normalized = " ".join(search_text.split()).casefold()
        if q in normalized:
            hits.append({**entry, "match_text": search_text})

    return hits