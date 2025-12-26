import streamlit as st
import pandas as pd
from openai import OpenAI
import re
import os

st.set_page_config(
    page_title="AI Customer Support Chatbot",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 Smart Customer Support Chatbot")
st.write("AI-powered chatbot for handling customer support queries in real time.")


client = OpenAI()

faq_data = {
    "question": [
        "How can I reset my password?",
        "What is your refund policy?",
        "How do I contact customer support?",
        "Where can I track my order?",
        "Do you provide international shipping?"
    ],
    "answer": [
        "You can reset your password by clicking on 'Forgot Password' on the login page.",
        "We offer a 7-day refund policy for unused products.",
        "You can contact customer support via email at support@example.com.",
        "Order tracking is available in the 'My Orders' section.",
        "Yes, we provide international shipping to selected countries."
    ]
}

faq_df = pd.DataFrame(faq_data)


def clean_text(text):
    return re.sub(r"[^a-zA-Z0-9 ]", "", text.lower())


def is_greeting(user_input):
    greetings = ["hi", "hello", "hey", "good morning", "good evening"]
    user_input = user_input.lower()
    return any(greet in user_input for greet in greetings)


def faq_match(user_input):
    user_input = clean_text(user_input)
    user_words = set(user_input.split())

    best_match = None
    max_overlap = 0

    for i, q in enumerate(faq_df['question']):
        q_words = set(clean_text(q).split())
        overlap = q_words.intersection(user_words)

        if len(overlap) > max_overlap:
            max_overlap = len(overlap)
            best_match = faq_df['answer'][i]

   
    if max_overlap >= 3:
        return best_match

    return None


def gpt_fallback(user_input):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful customer support assistant."},
            {"role": "user", "content": user_input}
        ]
    )
    return response.choices[0].message.content

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

user_input = st.text_input("Type your question here:")

if st.button("Send") and user_input:
    st.session_state.chat_history.append(("You", user_input))

    if is_greeting(user_input):
        bot_response = "Hello! 👋 How can I help you today?"
    else:
        faq_response = faq_match(user_input)
        if faq_response:
            bot_response = faq_response
        else:
            bot_response = gpt_fallback(user_input)

    st.session_state.chat_history.append(("Bot", bot_response))

st.write("---")
for sender, message in st.session_state.chat_history:
    if sender == "You":
        st.markdown(f"**🧑 You:** {message}")
    else:
        st.markdown(f"**🤖 Bot:** {message}")

st.write("---")
st.caption("Task 3 | AI-Powered Customer Support Chatbot | Streamlit + OpenAI")
