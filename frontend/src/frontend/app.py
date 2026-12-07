import streamlit as st
import requests
import os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000") # Default att fallback to om API_URL inte finns.


# ===STREAMLIT===
st.set_page_config(page_title="Brott-Boten")
st.title("Brott-Boten")
st.caption("Ställ frågor om lagar kring brott och straff i Sverige.")


# Chat historik
if "messages" not in st.session_state:
    st.session_state.messages = []

# Visa tidigare meddelanden i chatten
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Källor (BrottsBalken)"):
                st.write(", ".join(msg["sources"]))


# INputen från användaren

if prompt := st.chat_input("Fråga Brott-Boten om BrottsBalken"):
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
                        st.write(", ".join(sources))
                        
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer, "sources": sources}
                )
            except requests.exceptions.RequestException as e:
                st.error(f"Fel vid API anropet {e}")