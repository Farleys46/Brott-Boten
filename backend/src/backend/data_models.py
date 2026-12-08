from typing import Literal

from dotenv import load_dotenv
from lancedb.embeddings import get_registry
from lancedb.pydantic import LanceModel, Vector
from pydantic import BaseModel, Field

load_dotenv()

# in .env
# add COHERE_API_KEY=...
embedding_model = get_registry().get("cohere").create(name="embed-multilingual-v3.0")


class BBalkenChunk(LanceModel):
    # Flyttad hit från ingestion.py så att API:t kan använda den.

    chunk_id: str
    kapitel_nr: int
    kapitel_titel: str
    paragraf: str
    status: Literal["aktiv", "inaktiv"]
    raw_text: str
    context_text: str


class Paragraf(BBalkenChunk):
    """Schemat för LanceDB-tabellen. context_text embeddas automatiskt av Cohere."""

    status: str  # LanceDB kan inte lagra Literal, så tabellen sparar en vanlig sträng
    context_text: str = embedding_model.SourceField()
    embedding: Vector(embedding_model.ndims()) = embedding_model.VectorField()  # type: ignore


class Prompt(BaseModel):
    prompt: str = Field(description="fråga från användaren")


class RagResponse(BaseModel):
    answer: str = Field(
        description="svar på enkel svenska, baserat på hämtade paragrafer"
    )
    sources: list[str] = Field(description="chunk_id för paragraferna som användes")
    source_texts: dict[str, str] = Field(
        default_factory=dict, description="lagtexten för varje chunk_id i sources"
    )
