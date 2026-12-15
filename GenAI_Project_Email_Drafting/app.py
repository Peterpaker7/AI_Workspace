import streamlit as st
import ollama

MODEL = "llama3.2:1b"  # change to "llama3.2:3b" later for better quality

SYSTEM_PROMPT = (
    "You are an expert email writer. Given a reason and a tone, write a complete, "
    "ready-to-send email. Start with 'Subject: ...' on the first line, then a blank "
    "line, then a greeting, the body and a sign-off. Match the requested tone exactly. "
    "Do not invent facts, names or dates that were not given. "
    "Output only the email, with no explanations."
)


def stream_email(reason, tone, recipient, sender, length):
    user_prompt = (
        f"Reason for the email: {reason}\n"
        f"Tone: {tone}\n"
        f"Recipient: {recipient or 'not specified (use a generic greeting)'}\n"
        f"Sender name: {sender or 'not specified (use a generic sign-off)'}\n"
        f"Length: {length}"
    )
    stream = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        options={"temperature": 0.7},
        stream=True,
    )
    for chunk in stream:
        yield chunk["message"]["content"]


st.set_page_config(page_title="AI Email Drafter (Local)", page_icon="✉️")
st.title("✉️ AI Email Drafter")
st.caption(f"Runs fully on your computer with Ollama ({MODEL}). No API key needed.")

reason = st.text_area(
    "Reason / what the email is about",
    placeholder="e.g. I need to ask my manager for leave on Friday because of a family function",
)
tone = st.selectbox(
    "Tone",
    ["Professional", "Friendly", "Formal", "Apologetic", "Persuasive", "Urgent", "Casual"],
)
col1, col2 = st.columns(2)
recipient = col1.text_input("Recipient name (optional)")
sender = col2.text_input("Your name (optional)")
length = st.radio("Length", ["Short", "Medium", "Detailed"], horizontal=True)

if st.button("Generate email", type="primary"):
    if not reason.strip():
        st.warning("Please enter a reason first.")
    else:
        st.subheader("Your draft")
        try:
            email = st.write_stream(stream_email(reason, tone, recipient, sender, length))
            st.session_state["email"] = email
        except ollama.ResponseError as e:
            st.error(f"Model problem: {e}\n\nRun this in a terminal: ollama pull {MODEL}")
        except Exception as e:
            st.error(
                "Could not reach Ollama. Make sure the Ollama app is running "
                f"and you have run: ollama pull {MODEL}\n\nDetails: {e}"
            )

if "email" in st.session_state:
    st.download_button("Download as .txt", st.session_state["email"], file_name="email.txt")
