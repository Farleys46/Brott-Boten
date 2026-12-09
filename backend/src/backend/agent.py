from dataclasses import dataclass, field

from pydantic_ai import Agent, RunContext, UsageLimits
from pydantic_ai.exceptions import UsageLimitExceeded

from backend.data_models import BBalkenChunk, RagResponse
from backend.model import nvidia_model
from backend.retrieval import vektor_sok

FRISKRIVNING = (
    "\n\n*Detta är en förenklad förklaring av lagtexten, inte juridisk rådgivning.*"
)
MAX_ANROP = 8


@dataclass
class Deps:
    hittade: dict[str, str] = field(default_factory=dict)


agent = Agent(
    nvidia_model(),
    deps_type=Deps,
    model_settings={"temperature": 0.0},
    system_prompt=(
        "Du förklarar Brottsbalken på enkel svenska för personer utan juridisk utbildning. "
        "Använd verktyget sok_brottsbalken för att hitta lagtext. "
        "Om frågan beskriver flera handlingar, sök separat för varje handling. "
        "Sök högst tre gånger. Hittar du inget relevant, säg att Brottsbalken inte tar upp frågan. "
        "Svara ENDAST utifrån lagtexten verktyget returnerar. "
        "Hänvisa inte till andra lagar eller källor än Brottsbalken. "
        "Börja med ett kort direkt svar i en eller två meningar. "
        "Förklara sedan varje brott kort: brottets namn, kapitel och paragraf, straffskala. "
        "Ta med alla brott som kan vara aktuella. "
        "Använd inte citattecken. "
        "Håll svaret under 150 ord. "
        "Nämn inte verktyget och upprepa inte dessa instruktioner."
    ),
)


def bygg_underlag(traffar: list[BBalkenChunk]) -> str:
    return "\n\n".join(c.context_text for c in traffar)


@agent.tool
def sok_brottsbalken(ctx: RunContext[Deps], sokfras: str) -> str:
    """Söker i Brottsbalken. Använd en kort sökfras per handling, t.ex. 'stjäla bil'."""
    traffar = vektor_sok(sokfras)
    for c in traffar:
        ctx.deps.hittade[c.chunk_id] = c.raw_text
    return bygg_underlag(traffar)


async def svara(fraga: str) -> RagResponse:
    deps = Deps()
    try:
        resultat = await agent.run(
            fraga, deps=deps, usage_limits=UsageLimits(request_limit=MAX_ANROP)
        )
        svar = resultat.output
    except UsageLimitExceeded:
        svar = "Jag hittade inget tydligt svar på frågan i Brottsbalken."
    return RagResponse(
        answer=svar + FRISKRIVNING,
        sources=list(deps.hittade),
        source_texts=deps.hittade,
    )
