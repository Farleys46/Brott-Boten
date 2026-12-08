import streamlit as st
import requests
import os
import random
from pathlib import Path

from frontend.formatting import formatera_kalla

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000") # Default att fallback to om API_URL inte finns.
LOGO = Path(__file__).parent / "assets" / "logo.svg"
USER_AVATAR = Path(__file__).parent / "assets" / "user.svg"


# ===STREAMLIT===
st.set_page_config(page_title="Brott-Boten", page_icon=str(LOGO))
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
    st.caption("🟢 API är igång" if api_ok else "🔴 Får ingen kontakt med API")


# Chat historik
if "messages" not in st.session_state:
    st.session_state.messages = []

# Visa tidigare meddelanden i chatten
for msg in st.session_state.messages:
    avatar = str(LOGO) if msg["role"] == "assistant" else str(USER_AVATAR)
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Källor (BrottsBalken)"):
                st.write(", ".join(formatera_kalla(k) for k in msg["sources"]))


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
                
                st.markdown(answer)
                if sources:
                    with st.expander("Källor (BrottsBalken)"):
                        st.write(", ".join(formatera_kalla(k) for k in sources))
                        
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer, "sources": sources}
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