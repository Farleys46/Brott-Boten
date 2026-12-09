import re


# LÄNK TILL BROTTSBALKEN
RIKSDAGEN = (
    "https://www.riksdagen.se/sv/dokument-och-lagar/dokument/"
    "svensk-forfattningssamling/brottsbalk-1962700_sfs-1962-700/"
)


# DELAR UPP chunk_id TILL KAPITEL OCH PARAGRAF
def _kapitel_och_paragraf(chunk_id: str) -> tuple[str, str] | None:
    """'3_kap_4_a_§' ('3', '4_a_§')"""
    kapitel, separator, paragraf = chunk_id.partition("_kap_")
    if not separator:
        return None
    return kapitel, re.sub(r"_v\d+$", "", paragraf)


# GÖR OM chunk_id TILL ETT LÄSBART FORMAT
def formatera_kalla(chunk_id: str) -> str:
    """'3_kap_4_a_§' '3 kap. 4 a §'"""
    delar = _kapitel_och_paragraf(chunk_id)
    if delar is None:
        return chunk_id
    kapitel, paragraf = delar
    return f"{kapitel} kap. {paragraf.replace('_', ' ')}"


# LÄNK TILL PARAGRAFEN
def lank_till_paragraf(chunk_id: str) -> str:
    """'3_kap_4_a_§' 'https://www.riksdagen.se/.../#K3P4a'"""
    delar = _kapitel_och_paragraf(chunk_id)
    if delar is None:
        return RIKSDAGEN
    kapitel, paragraf = delar
    paragraf = paragraf.removesuffix("_§").replace("_", "")
    return f"{RIKSDAGEN}#K{kapitel}P{paragraf}"
