import re
from ingestion import BBalkenChunk

# Vanliga ord som inte säger så mycket
STOPPORD = {
    "vad", "är", "för", "att", "och", "en", "ett", "det", "som", "på",
    "av", "om", "den", "man", "med", "till", "i", "kan", "har",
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