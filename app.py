import os
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError
from streamlit.errors import StreamlitSecretNotFoundError


load_dotenv()

DATASET_PATH = Path(__file__).with_name("Airline_QA_Dataset_for_LLM_Training.xlsx")
MODEL = "gpt-4o-mini"
REQUIRED_COLUMNS = ["ID", "Category", "Question", "Answer"]

st.set_page_config(page_title="SkyNova Support", page_icon="✈️", layout="centered")


@st.cache_data
def load_qa_dataset(path: str) -> pd.DataFrame:
    data = pd.read_excel(path, sheet_name="QA Dataset")
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {', '.join(missing_columns)}")
    data = data[REQUIRED_COLUMNS].dropna(subset=["Question", "Answer"])
    if data.empty:
        raise ValueError("The QA Dataset sheet does not contain any question-and-answer rows.")
    return data


st.title("✈️ SkyNova Airways Support")
st.caption("Ask a question about the airline policies in the supplied dataset.")

try:
    qa_data = load_qa_dataset(str(DATASET_PATH))
except (FileNotFoundError, ValueError, OSError) as exc:
    st.error(f"Could not load the airline Q&A dataset: {exc}")
    st.stop()

with st.sidebar:
    st.subheader("Knowledge base")
    st.write(f"{len(qa_data)} support answers · {qa_data['Category'].nunique()} categories")
    st.caption("Answers are based only on the fictional SkyNova policies in the workbook.")
    if st.button("Start a new chat"):
        st.session_state.messages = []
        st.rerun()

    with st.expander("Browse the dataset"):
        st.dataframe(
            qa_data[["Category", "Question", "Answer"]],
            hide_index=True,
            width="stretch",
        )

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("What would you like to know?")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        try:
            api_key = st.secrets["OPENAI_API_KEY"]
        except (KeyError, StreamlitSecretNotFoundError):
            api_key = None
    if not api_key:
        st.error(
            "OPENAI_API_KEY is not set. Configure it in the local .env file or "
            "Streamlit Community Cloud app Secrets."
        )
        st.stop()

    knowledge = "\n".join(
        f"[{row.ID}] ({row.Category}) Q: {row.Question}\nA: {row.Answer}"
        for row in qa_data.itertuples(index=False)
    )
    system_message = (
        "You are SkyNova Airways' customer-support assistant. Answer using only the supplied "
        "dataset. Do not invent, assume, or supplement airline policies with outside knowledge. "
        "If the dataset does not answer the question, say that you cannot confirm it from the "
        "available information and suggest contacting SkyNova support. Be concise and friendly. "
        "When applicable, finish with the supporting dataset ID in brackets, such as [Q008]. "
        "The airline and policies are fictional.\n\n"
        f"DATASET:\n{knowledge}"
    )
    api_messages = [{"role": "system", "content": system_message}]
    api_messages.extend(st.session_state.messages[-12:])

    with st.chat_message("assistant"):
        with st.spinner("Checking the SkyNova support information..."):
            try:
                response = OpenAI(api_key=api_key).chat.completions.create(
                    model=MODEL,
                    messages=api_messages,
                    temperature=0.2,
                    max_completion_tokens=350,
                )
            except OpenAIError as exc:
                st.error(f"OpenAI request failed: {exc}")
                st.stop()
        answer = response.choices[0].message.content
        if not answer:
            st.error("OpenAI returned an empty answer. Please try asking again.")
            st.stop()
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
