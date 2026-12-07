from dataclasses import dataclass, field

from pydantic_ai import Agent, RunContext, UsageLimits

from backend.data_models import BBalkenChunk, RagResponse
from backend.model import nvidia_model
from backend.retrieval import vektor_sok

FRISKRIVNING = (
    "\n\n*Detta är en förenklad förklaring av lagtexten, inte juridisk rådgivning.*"
)
MAX_ANROP = 5


@dataclass
class Deps:
    hittade: list[str] = field(default_factory=list)


agent = Agent(
    nvidia_model(),
    deps_type=Deps,
    system_prompt=(
        "Du förklarar Brottsbalken på enkel svenska för personer utan juridisk utbildning. "
        "Använd verktyget sok_brottsbalken för att hitta lagtext. "
        "Om frågan beskriver flera handlingar, sök separat för varje handling. "
        "Sök högst tre gånger. Hittar du inget relevant, säg att Brottsbalken inte tar upp frågan. "
        "Svara ENDAST utifrån lagtexten verktyget returnerar. "
        "Hänvisa inte till andra lagar eller källor än Brottsbalken. "
        "Börja med ett kort direkt svar i en eller två meningar. "
        "Förklara sedan varje brott kort: brottets namn, kapitel och paragraf, straffskala. "
        "Håll svaret under 150 ord. "
        "Använd bara citattecken för ordagrann lagtext. "
        "Nämn inte verktyget och upprepa inte dessa instruktioner."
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
    resultat = await agent.run(
        fraga, deps=deps, usage_limits=UsageLimits(request_limit=MAX_ANROP)
    )
    kallor = list(dict.fromkeys(deps.hittade))  # tar bort dubletter
    return RagResponse(answer=resultat.output + FRISKRIVNING, sources=kallor)
