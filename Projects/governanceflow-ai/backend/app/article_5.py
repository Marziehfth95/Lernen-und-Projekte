import json

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from scripts.export_article_5 import OUTPUT


router = APIRouter(
    prefix="/regulations/dora/articles/5/entries",
    tags=["DORA Article 5"],
)


class Article5EntryResponse(BaseModel):
    id: str
    reference: str
    paragraph: int
    point: str
    subpoint: str | None
    text: str
    paragraph_2_intro: str
    point_i_intro: str | None
    pdf_start_page: int
    source_url: str
    source_sha256: str


@router.get("/{reference}", response_model=Article5EntryResponse)
def get_article_5_entry(reference: str):
    """Return one Article 5 entry, for example 5(2)(h) or 5(2)(i)(ii)."""
    try:
        article = json.loads(OUTPUT.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="DORA Article 5 is not available. Run the export first.",
        )

    matches = [
        entry for entry in article["entries"]
        if entry["reference"] == reference
    ]

    if not matches:
        raise HTTPException(
            status_code=404,
            detail=f"Reference {reference} not found.",
        )

    if len(matches) > 1:
        raise HTTPException(
            status_code=500,
            detail=f"Duplicate entries found for reference {reference}.",
        )

    entry = matches[0]
    return Article5EntryResponse(
        **entry,
        paragraph_2_intro=article["paragraph_2_intro"],
        point_i_intro=(
            article["point_i_intro"] if entry["subpoint"] is not None else None
        ),
        source_url=article["source_url"],
        source_sha256=article["source_sha256"],
    )