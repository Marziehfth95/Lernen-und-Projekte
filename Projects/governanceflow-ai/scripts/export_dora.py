import json
from hashlib import sha256
from pathlib import Path

from pypdf import PdfReader

from scripts.article_parser import extract_between_headings
from scripts.extract_dora import METADATA, PDF


OUTPUT = PDF.parents[2] / "processed" / f"{PDF.stem}_article_2.json"


def export_article_2(output: Path = OUTPUT) -> None:
    metadata = json.loads(METADATA.read_text(encoding="utf-8"))

    if sha256(PDF.read_bytes()).hexdigest() != metadata["sha256"]:
        raise ValueError("The PDF does not match the saved metadata.")

    reader = PdfReader(PDF)
    pages = (page.extract_text() or "" for page in reader.pages)

    text, page_numbers = extract_between_headings(
        pages,
        start_heading="Article 2 Scope",
        next_heading="Article 3 Definitions",
    )

    article = {
        "celex_id": metadata["celex_id"],
        "source_url": metadata["source_url"],
        "source_sha256": metadata["sha256"],
        "language": metadata["language"],
        "article_number": 2,
        "title": "Scope",
        "pdf_pages": page_numbers,
        "text": text,
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(article, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Saved: {output.name}")
    print(f"PDF pages: {page_numbers}")
    print(f"CELEX ID: {article['celex_id']}")


if __name__ == "__main__":
    export_article_2()