import json
import re
from hashlib import sha256

from pypdf import PdfReader

from scripts.article_parser import extract_article_3
from scripts.extract_dora import METADATA, PDF, ROOT


OUTPUT = ROOT / "data/processed/dora_2022_2554_en_article_3.json"

DEFINITION = re.compile(
    r"\(\s*(\d+)\s*\)\s*['\u2018\u2019]"
)


def export_definitions(output=OUTPUT):
    metadata = json.loads(METADATA.read_text(encoding="utf-8"))

    if sha256(PDF.read_bytes()).hexdigest() != metadata["sha256"]:
        raise ValueError("The PDF does not match the saved metadata.")

    reader = PdfReader(PDF)
    pages = [page.extract_text() or "" for page in reader.pages]
    text, page_numbers = extract_article_3(pages)

    # Locate each definition in the cleaned article text.
    matches = list(DEFINITION.finditer(text))
    numbers = [int(match.group(1)) for match in matches]

    if numbers != list(range(1, 66)):
        raise ValueError(f"Unexpected definition numbers: {numbers}")

    # Recover the start page from the original PDF pages.
    locations = [
        (int(match.group(1)), page_number)
        for page_number in page_numbers
        for match in DEFINITION.finditer(pages[page_number - 1])
    ]

    if [number for number, _ in locations] != numbers:
        raise ValueError("PDF locations do not match the extracted definitions.")

    definitions = []

    for index, match in enumerate(matches):
        number, start_page = locations[index]
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)

        definitions.append({
            "id": f"{metadata['celex_id']}:art-3:point-{number}",
            "number": number,
            "pdf_start_page": start_page,
            "text": text[match.start():end].strip(),
        })

    article = {
        "celex_id": metadata["celex_id"],
        "source_url": metadata["source_url"],
        "source_sha256": metadata["sha256"],
        "language": metadata["language"],
        "article_number": 3,
        "title": "Definitions",
        "pdf_pages": page_numbers,
        "text": text,
        "definitions": definitions,
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(article, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Saved: {output.name}")
    print(f"Definitions: {len(definitions)}")
    print(f"PDF pages: {page_numbers}")


if __name__ == "__main__":
    export_definitions()