import json
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = PROJECT_ROOT / "data/raw/regulations/dora_2022_2554_en.pdf"
METADATA_PATH = PROJECT_ROOT / "data/metadata/dora_2022_2554_en.json"
SOURCE_URL = (
    "https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/"
    "?uri=CELEX:32022R2554"
)


def download_dora():
    if PDF_PATH.is_file():
        print(f"Using local PDF: {PDF_PATH.name}")
        content = PDF_PATH.read_bytes()
    else:
        with urlopen(SOURCE_URL, timeout=60) as response:
            content = response.read()

    if not content.startswith(b"%PDF-"):
        raise ValueError("EUR-Lex did not return a PDF. No files were saved.")

    PDF_PATH.parent.mkdir(parents=True, exist_ok=True)
    METADATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    PDF_PATH.write_bytes(content)

    metadata = {
        "title": "Regulation (EU) 2022/2554 (DORA)",
        "celex_id": "32022R2554",
        "source": "EUR-Lex",
        "source_url": SOURCE_URL,
        "language": "en",
        "version": "Original Official Journal publication",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "sha256": sha256(content).hexdigest(),
    }

    METADATA_PATH.write_text(
        json.dumps(metadata, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"PDF saved: {PDF_PATH.name} ({len(content):,} bytes)")
    print(f"Metadata saved: {METADATA_PATH.name}")


if __name__ == "__main__":
    download_dora()