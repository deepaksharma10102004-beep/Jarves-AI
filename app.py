
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="Jarves AI",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 Jarves AI")
st.caption("Your Personal AI Assistant powered by Gemini")

@st.cache_resource
def get_client():
    return genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"],
        http_options=types.HttpOptions(
            timeout=30000
        )
    )

try:
    client = get_client()
except Exception:
    st.error("API connection problem. Please check Streamlit Secrets.")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.button("➕ New Chat"):
    st.session_state.messages = []
    st.rerun()

# Show previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Message Jarves AI...")

if prompt:
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    contents = []

    for message in st.session_state.messages:
        role = "user" if message["role"] == "user" else "model"
        contents.append({
            "role": role,
            "parts": [{"text": message["content"]}]
        })

    answer = ""

    with st.chat_message("assistant"):
        output = st.empty()

        try:
            with st.spinner("Jarves AI is thinking..."):
                stream = client.models.generate_content_stream(
                    model="gemini-3.5-flash-lite",
                    contents=contents
                )

                for chunk in stream:
                    if chunk.text:
                        answer += chunk.text
                        output.markdown(answer)

            if answer:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })
            else:
                st.warning("No response received. Please try again.")

        except Exception as e:
            st.error(f"Error: {e}")
