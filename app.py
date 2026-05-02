import streamlit as st
import pandas as pd
import plotly.express as px
import openai
import os

st.set_page_config(page_title="GPT Data Dashboard", layout="wide")

st.title("🤖 GPT-Powered Data Analytics Dashboard")

# Load API Key
openai.api_key = os.getenv("OPENAI_API_KEY")

# Upload dataset
uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.success("Dataset loaded")
else:
    df = pd.read_csv("Teen_Mental_Health_Dataset.csv")
    st.info("Using default dataset")

# Preview
st.subheader("📊 Data Preview")
st.dataframe(df.head())

# ---------------- FILTERS ----------------
st.subheader("🎯 Filters")

if "gender" in df.columns:
    gender = st.selectbox("Gender", ["All"] + list(df["gender"].dropna().unique()))
else:
    gender = "All"

filtered_df = df.copy()

if gender != "All" and "gender" in df.columns:
    filtered_df = filtered_df[filtered_df["gender"] == gender]

# ---------------- GPT CHAT ----------------
st.subheader("💬 Ask AI about your data")

user_query = st.text_input("Ask anything (e.g. 'What affects mental health the most?')")

def ask_gpt(question, data_sample):
    prompt = f"""
You are a data analyst AI.

Dataset sample:
{data_sample}

User question:
{question}

Instructions:
- Analyze the dataset
- Give insights
- Suggest a chart type if needed
- Keep it simple and clear
"""

    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful data analyst."},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content

if user_query:
    sample_data = filtered_df.head(20).to_string()

    with st.spinner("Thinking..."):
        answer = ask_gpt(user_query, sample_data)

    st.markdown("### 🧠 AI Insight")
    st.write(answer)

# ---------------- MANUAL CHART ----------------
st.subheader("📊 Manual Chart")

cols = filtered_df.columns.tolist()

x = st.selectbox("X axis", cols)
y = st.selectbox("Y axis", cols)

chart = st.selectbox("Chart", ["Line", "Bar", "Scatter"])

if st.button("Generate"):

    if chart == "Line":
        fig = px.line(filtered_df, x=x, y=y)
    elif chart == "Bar":
        fig = px.bar(filtered_df, x=x, y=y)
    else:
        fig = px.scatter(filtered_df, x=x, y=y)

    st.plotly_chart(fig, use_container_width=True)

# ---------------- DOWNLOAD ----------------
csv = filtered_df.to_csv(index=False)

st.download_button(
    "Download Data",
    csv,
    "filtered.csv",
    "text/csv"
)