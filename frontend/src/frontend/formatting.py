import re


def formatera_kalla(chunk_id: str) -> str:
    """'3_kap_4_a_§' -> '3 kap. 4 a §'"""
    kapitel, separator, paragraf = chunk_id.partition("_kap_")
    if not separator:
        return chunk_id
    paragraf = re.sub(r"_v\d+$", "", paragraf)
    return f"{kapitel} kap. {paragraf.replace('_', ' ')}"
