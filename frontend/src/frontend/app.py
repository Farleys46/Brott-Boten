import html
import re
import streamlit as st
import requests
import os
import random
from pathlib import Path


from frontend.formatting import RIKSDAGEN, formatera_kalla, lank_till_paragraf
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000") # Default att fallback to om API_URL inte finns.
LOGO = Path(__file__).parent / "assets" / "logo.svg" # Logotypen för Brott-Boten skapades med hjälp av LLM
USER_AVATAR = Path(__file__).parent / "assets" / "user.svg" # User avatar skapades också med hjälp av LLM


# ===STREAMLIT===
st.set_page_config(page_title="Brott-Boten", page_icon=str(LOGO), layout="wide")
st.markdown(
    """
    <style>
    :root {--innehall-bredd: 100rem;}
    [data-testid="stMainBlockContainer"],
    [data-testid="stBottomBlockContainer"] {
        max-width: var(--innehall-bredd);
    }
    /* Källorna: paragrafnamn som går att klicka på för att visa lagtexten */
    .kalla summary {
        cursor: pointer;
        font-weight: 600;
        color: #5B9BF0;
        list-style: none;
    }
    /* Döljer webbläsarens pil */
    .kalla summary::-webkit-details-marker {
        display: none;
    }
    /* "visa text"/"dölj" efter paragraf */
    .kalla summary::after {
        content: "visa text";
        margin-left: 0.5rem;
        font-size: 0.75rem;
        font-weight: 400;
        color: #E6EDF7;
        opacity: 0.6;
    }
    .kalla[open] summary::after {
        content: "dölj";
    }
    .kalla p {
        white-space: pre-line;
        opacity: 0.8;
        font-size: 0.9rem;
    }
    /* "Lag (2019:805)." på en egen rad under lagtexten */
    .lagref {
        display: block;
        margin-top: 0.75rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.logo(str(LOGO), size="large")
st.title("Brott-Boten")
st.caption("Ställ frågor om lagar kring brott och straff i Sverige.")


# Sidopanel
with st.sidebar:
    st.header("Om Brott-Boten")
    st.write("Söker i Brottsbalken och förklarar paragraferna på Svenska.")
    st.warning("Brott-Boten ger inte juridisk rådgivning.")

    try:
        api_ok = requests.get(f"{API_URL}/health", timeout=3).ok
    except requests.exceptions.RequestException:
        api_ok = False
    st.divider()
    st.caption(":green[API är igång]" if api_ok else ":red[Får ingen kontakt med API]")


# Lägger "Lag (år:nummer)." i slutet av lagtexten i ett eget block och tar bort understrecken runt den
def lagtext_med_hanvisning(text: str) -> str:
    text = html.escape(text)  # så att lagtexten visas som text och inte tolkas som HTML
    return re.sub(r"\s*_?(Lag \(\d{4}:\d+\))_?\.\s*$", r'<em class="lagref">\1.</em>', text)


def visa_kallor(sources: list[str], source_texts: dict[str, str]) -> None:
    with st.expander("Källor (BrottsBalken)"):
        for kalla in sources:
            namn = formatera_kalla(kalla)
            lank = lank_till_paragraf(kalla)
            # details används eftersom Streamlit inte tillåter en expander inuti en annan
            if kalla in source_texts:
                st.markdown(
                    f'<details class="kalla"><summary>{namn}</summary>'
                    f"<p>{lagtext_med_hanvisning(source_texts[kalla])}</p>"
                    f'<a href="{lank}" target="_blank">Läs på riksdagen.se</a></details>',
                    unsafe_allow_html=True,
                )
            else:  # gamla svar utan lagtext
                st.markdown(f"**[{namn}]({lank})**")
        st.divider()
        st.caption(f"Lagtext från [Brottsbalken (1962:700), Sveriges riksdag]({RIKSDAGEN})")


# Chat historik
if "messages" not in st.session_state:
    st.session_state.messages = []

# Visa tidigare meddelanden i chatten
for msg in st.session_state.messages:
    avatar = str(LOGO) if msg["role"] == "assistant" else str(USER_AVATAR)
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])
        if msg.get("sources"):
            visa_kallor(msg["sources"], msg.get("source_texts", {}))


# INputen från användaren
prompt = st.chat_input("Fråga om BrottsBalken")
prompt = prompt or st.session_state.pop("vald_fraga", None)

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar=str(USER_AVATAR)):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar=str(LOGO)):
        with st.spinner("Söker i Brottsbalken..."):
            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    json={"question": prompt},
                    timeout=60,
                )
                response.raise_for_status()
                data = response.json()
                answer = data["answer"]
                sources = data.get("sources", [])
                source_texts = data.get("source_texts", {})

                st.markdown(answer)
                if sources:
                    visa_kallor(sources, source_texts)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                        "source_texts": source_texts,
                    }
                )
            except requests.exceptions.RequestException as e:
                st.error(f"Fel vid API anropet {e}")


# Exempelfrågor när chatten är tom
ANTAL_EXEMPEL = 5
EXEMPELFRAGOR = [
    "Vad är straffet för stöld?",
    "Vad är skillnaden mellan mord och dråp?",
    "När blir man straffmyndig?",
    "Vad räknas som olaga hot?",
    "Vad är skillnaden mellan stöld och snatteri?",
    "Vad är straffet för misshandel?",
    "Vad räknas som rån?",
    "Vad är bedrägeri?",
    "Vad innebär ofredande?",
    "Vad räknas som förtal?",
    "Vad är häleri?",
    "Vad räknas som skadegörelse?",
    "Vad är utpressning?",
    "Vad innebär olaga intrång?",
    "Vad är förskingring?",
    "Vad räknas som mened?",
    "Vad innebär nödvärn?",
    "När preskriberas ett brott?",
    "Vad är skillnaden mellan villkorlig dom och skyddstillsyn?",
    "Vad räknas som sexuellt ofredande?",
]

if "exempelfragor" not in st.session_state:
    st.session_state.exempelfragor = random.sample(EXEMPELFRAGOR, ANTAL_EXEMPEL)

if not st.session_state.messages:
    st.write("**Prova att fråga:**")
    for exempel in st.session_state.exempelfragor:
        if st.button(exempel):
            st.session_state.vald_fraga = exempel
            st.rerun()

elif st.button("Rensa chatten"):
    st.session_state.messages = []
    tidigare = st.session_state.exempelfragor
    nya = [fraga for fraga in EXEMPELFRAGOR if fraga not in tidigare]
    st.session_state.exempelfragor = random.sample(nya, ANTAL_EXEMPEL)
    st.rerun()