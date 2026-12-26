import re


def split_level(text: str, pattern: str, expected: list[str]):
    """Keep the introduction and split only at the expected markers."""
    parts = re.split(pattern, text)
    introduction = parts[0].strip()
    sections = [part.strip() for part in parts[1:]]
    markers = [part.split(maxsplit=1)[0] for part in sections]

    if markers != expected:
        raise ValueError(f"Expected {expected}, found {markers}")

    return introduction, dict(zip(markers, sections, strict=True))


def parse_article_5(text: str) -> dict:
    """Parse the structure of the English DORA Article 5 export."""
    heading, paragraphs = split_level(
        text,
        r"(?<!\S)(?=\d+\.\s)",
        ["1.", "2.", "3.", "4."],
    )

    paragraph_2_intro, points = split_level(
        paragraphs["2."],
        r"(?<=: )(?=\(a\) )|(?<=; )(?=\([a-z]\) )",
        [f"({letter})" for letter in "abcdefghi"],
    )

    point_i_intro, subpoints = split_level(
        points["(i)"],
        r"(?<=: )(?=\(i\) )|(?<=, )(?=\(i{2,3}\) )",
        ["(i)", "(ii)", "(iii)"],
    )

    return {
        "heading": heading,
        "paragraphs": paragraphs,
        "paragraph_2_intro": paragraph_2_intro,
        "points": points,
        "point_i_intro": point_i_intro,
        "subpoints": subpoints,
    }