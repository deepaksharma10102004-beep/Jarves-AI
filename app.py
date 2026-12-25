
import streamlit as st
from google import genai
from google.genai import types, errors

st.set_page_config(
    page_title="Jarves AI",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 Jarves AI")
st.caption("Your Personal AI Assistant powered by Gemini")

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.button("➕ New Chat"):
    st.session_state.messages = []
    st.rerun()

# Configure automatic retries
retry_options = types.HttpRetryOptions(
    attempts=3,
    initial_delay=1.0,
    max_delay=8.0,
    http_status_codes=[408, 429, 500, 502, 503, 504]
)

try:
    client = genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"],
        http_options=types.HttpOptions(
            retry_options=retry_options
        )
    )
except Exception:
    st.error("API setup problem. Please check secrets.toml.")
    st.stop()

# Display chat history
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

    # Primary and backup models
    models = [
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite"
    ]

    with st.chat_message("assistant"):
        with st.spinner("Jarves AI is thinking..."):
            answer = None

            for model in models:
                try:
                    response = client.models.generate_content(
                        model=model,
                        contents=contents
                    )

                    answer = response.text

                    if answer:
                        st.markdown(answer)
                        break

                except errors.APIError as e:
                    if e.code in [408, 429, 500, 502, 503, 504]:
                        continue
                    st.error(f"Gemini API Error: {e}")
                    break

                except Exception as e:
                    st.error(f"Unexpected error: {e}")
                    break

            if answer:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })
            elif not st.session_state.get("messages")[-1].get("content") == "":
                st.warning(
                    "Both Gemini models are temporarily unavailable. "
                    "Please try again later."
                )
