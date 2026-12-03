from pathlib import Path

from pydantic_ai import Agent

from ingestion import chunk_brottsbalken, sokbara_chunks
from backend.model import nvidia_model
from backend.retrieval import sok

MD_PATH = Path("brottsbalken.md")
SOKBARA = sokbara_chunks(chunk_brottsbalken(MD_PATH))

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


def bygg_underlag(traffar) -> str:
    return "\n\n".join(c.context_text for c in traffar)


async def svara(fraga: str) -> dict:
    traffar = sok(fraga, SOKBARA)
    prompt = f"Utdrag:\n{bygg_underlag(traffar)}\n\nFråga: {fraga}"
    resultat = await agent.run(prompt)
    return {"svar": resultat.output, "kallor": [c.chunk_id for c in traffar]}
