import json

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from backend.app.article_5_search import search_article_5
from scripts.export_article_5 import OUTPUT

from backend.app.definition_links import find_definition_links
from scripts.export_definitions import OUTPUT as DEFINITIONS_OUTPUT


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


class Article5SearchResult(Article5EntryResponse):
    match_text: str


def load_article() -> dict:
    try:
        return json.loads(OUTPUT.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="DORA Article 5 is not available. Run the export first.",
        )


def with_context(article: dict, entry: dict) -> dict:
    return {
        **entry,
        "paragraph_2_intro": article["paragraph_2_intro"],
        "point_i_intro": (
            article["point_i_intro"] if entry["subpoint"] is not None else None
        ),
        "source_url": article["source_url"],
        "source_sha256": article["source_sha256"],
    }


@router.get("", response_model=list[Article5SearchResult])
def find_article_5_entries(q: str = Query(min_length=1, max_length=100)):
    """Search Article 5(2) entries without counting nested text twice."""
    if not q.strip():
        raise HTTPException(
            status_code=422,
            detail="Search query must not be blank.",
        )

    article = load_article()
    hits = search_article_5(article, q)
    return [with_context(article, hit) for hit in hits]

class DefinitionLink(BaseModel):
    definition_id: str
    reference: str
    term: str
    matched_text: str
    match_type: str
    start: int
    end: int
    pdf_start_page: int


class Article5EntryDetail(Article5EntryResponse):
    definition_links: list[DefinitionLink] | None = None


def load_definition_links(article: dict, text: str) -> list[dict]:
    try:
        article_3 = json.loads(DEFINITIONS_OUTPUT.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="DORA Article 3 is not available. Run the definitions export first.",
        )
    except (OSError, ValueError) as exc:
        raise HTTPException(
            status_code=503,
            detail="The DORA Article 3 export could not be read.",
        ) from exc

    source_hash = article.get("source_sha256")
    if (
        not isinstance(article_3, dict)
        or not source_hash
        or article_3.get("source_sha256") != source_hash
    ):
        raise HTTPException(
            status_code=503,
            detail="Cannot verify that both exports come from the same PDF.",
        )

    definitions = article_3.get("definitions")
    if not isinstance(definitions, list) or not definitions:
        raise HTTPException(
            status_code=503,
            detail="The DORA Article 3 export contains no usable definitions.",
        )

    try:
        return find_definition_links(text, definitions)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=503,
            detail="The DORA Article 3 definitions could not be processed.",
        ) from exc

@router.get(
    "/{reference}",
    response_model=Article5EntryDetail,
    response_model_exclude_unset=True,
)
def get_article_5_entry(reference: str, include_definitions: bool = False):
    """Return one Article 5 entry, for example 5(2)(h) or 5(2)(i)(ii)."""
    article = load_article()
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

    result = with_context(article, matches[0])

    if include_definitions:
        result["definition_links"] = load_definition_links(article, result["text"])

    return result