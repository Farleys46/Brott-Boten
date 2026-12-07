import re
from functools import cache

import lancedb

from backend.constants import TABLE_NAME, VECTOR_DATABASE_PATH
from backend.data_models import BBalkenChunk

AKTIV = "status = 'aktiv'"


@cache
def get_table():
    return lancedb.connect(uri=VECTOR_DATABASE_PATH).open_table(TABLE_NAME)


def till_chunk(rad: dict) -> BBalkenChunk:
    return BBalkenChunk(**{k: rad[k] for k in BBalkenChunk.model_fields})


# ______ Vektorsök (lanceDB ? Cohere) _____


def vektor_sok(fraga: str, antal: int = 5) -> list[BBalkenChunk]:
    rader = (
        get_table().search(fraga).where(AKTIV, prefilter=True).limit(antal).to_list()
    )
    return [till_chunk(r) for r in rader]


# _____ orginal sök, resultat jämföelse i julius_eda ______
# Vanliga ord som inte säger så mycket

STOPPORD = {
    "vad",
    "är",
    "för",
    "att",
    "och",
    "en",
    "ett",
    "det",
    "som",
    "på",
    "av",
    "om",
    "den",
    "man",
    "med",
    "till",
    "i",
    "kan",
    "har",
    "någon",
    "något",
}


def tokenisera(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.lower())) - STOPPORD


def sok(fraga: str, chunks: list[BBalkenChunk], antal: int = 5) -> list[BBalkenChunk]:
    """Returnerar de `antal` chunks som delar flest ord med frågan."""
    fraga_ord = tokenisera(fraga)

    def poang(chunk: BBalkenChunk) -> int:
        return len(fraga_ord & tokenisera(chunk.context_text))

    traffar = sorted(chunks, key=poang, reverse=True)[:antal]
    return [c for c in traffar if poang(c) > 0]


# _____ ersätter SOKBARA _____
@cache
def aktiva_chunks() -> list[BBalkenChunk]:
    rader = get_table().search().where(AKTIV).limit(None).to_list()
    return [till_chunk(r) for r in rader]


def keyword_sok(fraga: str, antal: int = 5) -> list[BBalkenChunk]:
    """Returnerar de chunks som delar flest ord med frågan."""
    fraga_ord = tokenisera(fraga)
    poang = {
        c.chunk_id: len(fraga_ord & tokenisera(c.context_text)) for c in aktiva_chunks()
    }
    traffar = sorted(aktiva_chunks(), key=lambda c: poang[c.chunk_id], reverse=True)[
        :antal
    ]
    return [c for c in traffar if poang[c.chunk_id] > 0]
