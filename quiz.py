
import streamlit as st
import json
import re


def generate_quiz(client, pdf_text):

    prompt = f"""
    Create 5 multiple-choice questions from the PDF.

    Return ONLY valid JSON in this format:
    {{
        "questions": [
            {{
                "question": "Question text",
                "options": ["A", "B", "C", "D"],
                "answer": "A",
                "explanation": "Explanation"
            }}
        ]
    }}

    The answer must exactly match one option.
    Use only the PDF content.

    PDF Content:
    {pdf_text[:20000]}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = response.text.strip()

    result = re.sub(r"^```json\s*", "", result)
    result = re.sub(r"\s*```$", "", result)

    quiz_data = json.loads(result)

    return quiz_data


def show_quiz(quiz_data):

    st.subheader("📝 AI Generated Quiz")

    questions = quiz_data.get("questions", [])

    if not questions:
        st.warning("No questions generated.")
        return

    if "quiz_submitted" not in st.session_state:
        st.session_state.quiz_submitted = False

    with st.form("quiz_form"):

        answers = {}

        for i, q in enumerate(questions):

            st.markdown(f"### Q{i + 1}. {q['question']}")

            answers[i] = st.radio(
                "Select your answer:",
                q["options"],
                key=f"quiz_answer_{i}"
            )

            st.divider()

        submitted = st.form_submit_button("Submit Quiz")

    if submitted:

        score = 0

        for i, q in enumerate(questions):

            if answers[i] == q["answer"]:
                score += 1

        st.success(
            f"Your Score: {score}/{len(questions)}"
        )

        for i, q in enumerate(questions):

            st.markdown(f"**Q{i + 1}. {q['question']}**")

            if answers[i] == q["answer"]:
                st.success("Correct Answer!")
            else:
                st.error(
                    f"Incorrect. Correct answer: {q['answer']}"
                )

            st.info(
                f"Explanation: {q['explanation']}"
            )
