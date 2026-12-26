import json

from fastapi import APIRouter, HTTPException, Path, Query
from pydantic import BaseModel

from backend.app.definition_search import search_definitions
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


class DefinitionSearchResult(DefinitionResponse):
    term: str
    match_type: str


def load_article() -> dict:
    try:
        return json.loads(OUTPUT.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="DORA definitions are not available. Run the export first.",
        )


@router.get("", response_model=list[DefinitionSearchResult])
def find_definitions(q: str = Query(min_length=1, max_length=100)):
    """Search DORA Article 3 by term or definition text."""
    if not q.strip():
        raise HTTPException(
            status_code=422,
            detail="Search query must not be blank.",
        )

    article = load_article()
    try:
        hits = search_definitions(article["definitions"], q)
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return [
        DefinitionSearchResult(**hit, source_url=article["source_url"])
        for hit in hits
    ]


@router.get("/{number}", response_model=DefinitionResponse)
def get_definition(number: int = Path(ge=1)):
    """Return one DORA Article 3 definition with its source."""
    article = load_article()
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