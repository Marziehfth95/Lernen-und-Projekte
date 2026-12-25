import json
import re
from hashlib import sha256
from pathlib import Path

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "data/raw/regulations/dora_2022_2554_en.pdf"
METADATA = ROOT / "data/metadata/dora_2022_2554_en.json"
OUTPUT = ROOT / "data/processed/dora_2022_2554_en_article_1.json"


def extract_article_1():
    metadata = json.loads(METADATA.read_text(encoding="utf-8"))

    if sha256(PDF.read_bytes()).hexdigest() != metadata["sha256"]:
        raise ValueError("The PDF does not match the saved metadata.")

    reader = PdfReader(PDF)
    pattern = re.compile(
        r"\bArticle 1\s+Subject matter\b.*?"
        r"(?=\s+\(29\)\s+Regulation \(EU\) 2018/1725\b)",
        re.IGNORECASE,
    )

    for page_number, page in enumerate(reader.pages, start=1):
        text = " ".join((page.extract_text() or "").split())
        match = pattern.search(text)
        if not match:
            continue

        article = {
            "celex_id": metadata["celex_id"],
            "source_url": metadata["source_url"],
            "source_sha256": metadata["sha256"],
            "language": metadata["language"],
            "article_number": 1,
            "title": "Subject matter",
            "pdf_pages": [page_number],
            "official_journal_page": "L 333/23",
            "text": match.group(),
        }

        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(
            json.dumps(article, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        print(f"Article 1 saved: {OUTPUT.name}")
        print(f"PDF page: {page_number}")
        print(f"Text ending: {article['text'][-180:]}")
        return

    raise ValueError("Could not find the full text of Article 1 on one page.")


if __name__ == "__main__":
    extract_article_1()