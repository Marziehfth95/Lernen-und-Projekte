import json

from fastapi import APIRouter, HTTPException, Path
from pydantic import BaseModel

from scripts.export_definitions import OUTPUT


router = APIRouter(
    prefix="/regulations/dora/articles/3/definitions",
    tags=["DORA Definitions"],
)


class DefinitionResponse(BaseModel):
    id: str
    number: int
    text: str
    pdf_start_page: int
    source_url: str


@router.get("/{number}", response_model=DefinitionResponse)
def get_definition(number: int = Path(ge=1)):
    """Return one DORA Article 3 definition with its source."""
    try:
        article = json.loads(OUTPUT.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="DORA definitions are not available. Run the export first.",
        )

    matches = [
        item for item in article["definitions"]
        if item["number"] == number
    ]

    if not matches:
        raise HTTPException(
            status_code=404,
            detail=f"Definition {number} not found.",
        )

    if len(matches) > 1:
        raise HTTPException(
            status_code=500,
            detail=f"Duplicate entries found for definition {number}.",
        )

    return DefinitionResponse(
        **matches[0],
        source_url=article["source_url"],
    )