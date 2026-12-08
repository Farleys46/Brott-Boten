import streamlit as st
import requests
import os

from frontend.formatting import formatera_kalla

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000") # Default att fallback to om API_URL inte finns.


# ===STREAMLIT===
st.set_page_config(page_title="Brott-Boten")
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
    if api_ok:
        st.success("API är igång")
    else:
        st.error("Får ingen kontakt med API")

    if st.button("Rensa chatten"):
        st.session_state.messages = []
        st.rerun()


# Chat historik
if "messages" not in st.session_state:
    st.session_state.messages = []

# Visa tidigare meddelanden i chatten
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Källor (BrottsBalken)"):
                st.write(", ".join(formatera_kalla(k) for k in msg["sources"]))


# INputen från användaren

prompt = st.chat_input("Fråga Brott-Boten om BrottsBalken")
prompt = prompt or st.session_state.pop("vald_fraga", None)

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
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
EXEMPELFRAGOR = [
    "Vad är straffet för stöld?",
    "Vad är skillnaden mellan mord och dråp?",
    "När blir man straffmyndig?",
    "Vad räknas som olaga hot?",
]

if not st.session_state.messages:
    st.write("**Prova att fråga:**")
    for exempel in EXEMPELFRAGOR:
        if st.button(exempel):
            st.session_state.vald_fraga = exempel
            st.rerun()