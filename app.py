
import streamlit as st
import os
import hashlib
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
from quiz import generate_quiz, show_quiz

# ---------------- CONFIG ----------------

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

st.set_page_config(
    page_title="AI PDF Assistant",
    page_icon="🤖",
    layout="wide"
)

# ---------------- CSS ----------------

if os.path.exists("assets/style.css"):
    with open("assets/style.css", encoding="utf-8") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

# ---------------- SESSION STATE ----------------

if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = ""

if "pdf_name" not in st.session_state:
    st.session_state.pdf_name = ""

if "pdf_signature" not in st.session_state:
    st.session_state.pdf_signature = ""

if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = None

# ---------------- API CONNECTION ----------------

st.title("🤖 AI PDF Learning Assistant")

if not API_KEY:
    st.error("Gemini API Key not found!")
    st.info("Please add GEMINI_API_KEY in your .env file.")
    st.stop()

client = genai.Client(api_key=API_KEY)

st.sidebar.title("🤖 AI PDF Assistant")
st.sidebar.success("Gemini AI Connected")

menu = st.sidebar.radio(
    "Navigation",
    [
        "PDF Upload",
        "AI Chat",
        "Quiz Generator"
    ]
)

st.sidebar.divider()
st.sidebar.info("AI Powered PDF Learning Assistant")

# ---------------- PDF UPLOAD ----------------

if menu == "PDF Upload":

    st.header("📄 Upload Your PDF")

    st.write("Upload a PDF document to start learning with AI.")

    uploaded_file = st.file_uploader(
        "Choose PDF File",
        type=["pdf"],
        key="pdf_uploader"
    )

    if uploaded_file:

        file_bytes = uploaded_file.getvalue()
        signature = hashlib.sha256(file_bytes).hexdigest()

        if signature != st.session_state.pdf_signature:

            try:
                reader = PdfReader(uploaded_file)

                pdf_text = ""

                for page in reader.pages:
                    pdf_text += page.extract_text() or ""

                if pdf_text.strip():

                    st.session_state.pdf_text = pdf_text
                    st.session_state.pdf_name = uploaded_file.name
                    st.session_state.pdf_signature = signature
                    st.session_state.quiz_data = None

                    st.success("PDF uploaded successfully!")

                else:
                    st.warning("No readable text found in this PDF.")

            except Exception as e:
                st.error(f"PDF Error: {e}")

    if st.session_state.pdf_text:

        st.divider()
        st.success(f"Current PDF: {st.session_state.pdf_name}")

        st.write(
            "Extracted text:",
            len(st.session_state.pdf_text),
            "characters"
        )

# ---------------- AI CHAT ----------------

elif menu == "AI Chat":

    st.header("💬 Chat With Your PDF")

    if not st.session_state.pdf_text:

        st.warning("Please upload a PDF first.")

    else:

        st.success(f"PDF Loaded: {st.session_state.pdf_name}")

        question = st.text_input(
            "Ask anything about your PDF:",
            key="chat_question"
        )

        if st.button("Ask AI"):

            if question.strip():

                prompt = f"""
Answer the question using only the information
provided in the PDF.

If the answer is not available in the PDF,
clearly say that it is not mentioned.

PDF Content:
{st.session_state.pdf_text[:20000]}

Question:
{question}
"""

                with st.spinner("AI is thinking..."):

                    try:

                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=prompt
                        )

                        st.subheader("🤖 AI Answer")
                        st.write(response.text)

                    except Exception as e:
                        st.error(f"AI Error: {e}")

            else:
                st.warning("Please enter a question.")

# ---------------- QUIZ GENERATOR ----------------

elif menu == "Quiz Generator":

    st.header("📝 AI Quiz Generator")

    if not st.session_state.pdf_text:

        st.warning("Please upload a PDF first.")

    else:

        st.success(f"PDF Loaded: {st.session_state.pdf_name}")

        if st.button("Generate Quiz"):

            with st.spinner("AI is generating your quiz..."):

                try:

                    quiz_data = generate_quiz(
                        client,
                        st.session_state.pdf_text
                    )

                    st.session_state.quiz_data = quiz_data

                except Exception as e:
                    st.error(f"Quiz Error: {e}")

        if st.session_state.quiz_data is not None:

            st.divider()
            show_quiz(st.session_state.quiz_data)

# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "AI PDF Learning Assistant | Powered by Google Gemini"
)
