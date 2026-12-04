from pydantic_ai import Agent, RunContext

from dataclasses import dataclass, field

from backend.data_models import BBalkenChunk, RagResponse
from backend.model import nvidia_model
from backend.retrieval import vektor_sok


@dataclass
class Deps:
    hittade: list[str] = field(default_factory=list)


agent = Agent(
    nvidia_model(),
    deps_type=Deps,
    system_prompt=(
        "Du förklarar Brottsbalken på enkel svenska. "
        "Använd verktyget sok_brottsbalken för att hitta lagtext. "
        "Om frågan beskriver flera handlingar, sök separat för varje handling. "
        "Svara ENDAST utifrån det verktyget returnerar och ange alltid kapitel och paragraf. "
        "Finns svaret inte där, säg det. Du ger inte juridisk rådgivning."
    ),
)


def bygg_underlag(traffar: list[BBalkenChunk]) -> str:
    return "\n\n".join(c.context_text for c in traffar)


@agent.tool
def sok_brottsbalken(ctx: RunContext[Deps], sokfras: str) -> str:
    """Söker i Brottsbalken. Använd en kort sökfras per handling, t.ex. 'stjäla bil'."""
    traffar = vektor_sok(sokfras)
    ctx.deps.hittade.extend(c.chunk_id for c in traffar)
    return bygg_underlag(traffar)


async def svara(fraga: str) -> RagResponse:
    deps = Deps()
    resultat = await agent.run(fraga, deps=deps)
    kallor = list(dict.fromkeys(deps.hittade))  # tar bort dubletter
    return RagResponse(answer=resultat.output, sources=kallor)
