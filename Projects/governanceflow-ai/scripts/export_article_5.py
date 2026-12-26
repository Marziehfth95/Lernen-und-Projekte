import json
from hashlib import sha256
from io import BytesIO

from pypdf import PdfReader

from scripts.article_5_structure import parse_article_5
from scripts.article_parser import extract_article_5
from scripts.extract_dora import METADATA, PDF, ROOT


OUTPUT = ROOT / "data/processed/dora_2022_2554_en_article_5.json"


def locate_page(content: str, page_texts: dict[int, str], label: str) -> int:
    """Require one occurrence of the complete text on a single PDF page."""
    matches = [
        number
        for number, page_text in page_texts.items()
        for _ in range(page_text.count(content))
    ]
    if len(matches) != 1:
        raise ValueError(f"{label}: expected one PDF match, found {matches}")
    return matches[0]


def export_article_5(output=OUTPUT):
    metadata = json.loads(METADATA.read_text(encoding="utf-8"))
    pdf_bytes = PDF.read_bytes()

    if sha256(pdf_bytes).hexdigest() != metadata["sha256"]:
        raise ValueError("The PDF does not match the saved metadata.")

    reader = PdfReader(BytesIO(pdf_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    text, numbers = extract_article_5(pages)
    article = parse_article_5(text)

    page_texts = {
        number: " ".join(pages[number - 1].split())
        for number in numbers
    }

    base_id = f"{metadata['celex_id']}:art-5:para-2"
    entries = []

    for marker, content in article["points"].items():
        letter = marker[1:-1]
        label = f"5(2){marker}"
        entries.append({
            "id": f"{base_id}:point-{letter}",
            "reference": label,
            "paragraph": 2,
            "point": letter,
            "subpoint": None,
            "pdf_start_page": locate_page(content, page_texts, label),
            "text": content,
        })

    for marker, content in article["subpoints"].items():
        roman = marker[1:-1]
        label = f"5(2)(i){marker}"
        entries.append({
            "id": f"{base_id}:point-i:subpoint-{roman}",
            "reference": label,
            "paragraph": 2,
            "point": "i",
            "subpoint": roman,
            "pdf_start_page": locate_page(content, page_texts, label),
            "text": content,
        })

    result = {
        "celex_id": metadata["celex_id"],
        "source_url": metadata["source_url"],
        "source_sha256": metadata["sha256"],
        "language": metadata["language"],
        "article_number": 5,
        "title": article["heading"].removeprefix("Article 5 "),
        "pdf_pages": numbers,
        "text": text,
        "paragraphs": article["paragraphs"],
        "paragraph_2_intro": article["paragraph_2_intro"],
        "point_i_intro": article["point_i_intro"],
        "entries": entries,
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Saved: {output.name}")
    print(f"PDF pages: {numbers}")
    print(f"Entries: {len(entries)}")


if __name__ == "__main__":
    export_article_5()