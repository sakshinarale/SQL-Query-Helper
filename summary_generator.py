"""Explain query results in plain English."""
from sql_generator import ask_model

PREVIEW_ROWS = 20


def summarize(question, df):
    if df.empty:
        return "No matching records were found."

    return ask_model(
        "Summarise database results in 2 to 5 short English sentences. "
        "Use only the numbers given. Money is in Indian rupees (₹).",
        "Question: {question}\nTotal rows: {total}\nFirst rows:\n{data}",
        question=question,
        total=len(df),
        data=df.head(PREVIEW_ROWS).to_string(index=False),
    )
