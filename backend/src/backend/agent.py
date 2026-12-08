from pydantic_ai import Agent

from backend.data_models import BBalkenChunk, RagResponse
from backend.model import nvidia_model
from backend.retrieval import vektor_sok

agent = Agent(
    nvidia_model(),
    system_prompt=(
        "Du förklarar Brottsbalken på enkel svenska. "
        "Svara ENDAST utifrån utdragen du får. "
        "Ange alltid kapitel och paragraf. "
        "Finns svaret inte i utdragen, säg det. "
        "Du ger inte juridisk rådgivning."
    ),
)


def bygg_underlag(traffar: list[BBalkenChunk]) -> str:
    return "\n\n".join(c.context_text for c in traffar)


async def svara(fraga: str, sok=vektor_sok) -> dict:
    traffar = sok(fraga)
    prompt = f"Utdrag:\n{bygg_underlag(traffar)}\n\nFråga: {fraga}"
    resultat = await agent.run(prompt)
    return RagResponse(
        answer=resultat.output,
        sources=[c.chunk_id for c in traffar],
        source_texts={c.chunk_id: c.raw_text for c in traffar},
    )
