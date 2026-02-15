
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Advanced Prompt-to-Visualization Agent", layout="wide")
st.title("🤖 Intelligent Prompt-to-Visualization Agent (Advanced)")

st.write("Upload a dataset and describe what you want to see (e.g., 'Show trend and comparison').")

uploaded = st.file_uploader("Upload CSV File", type=["csv"])

def detect_tasks(prompt):
    prompt = prompt.lower()
    tasks = []
    if "trend" in prompt or "over time" in prompt or "growth" in prompt:
        tasks.append("trend")
    if "compare" in prompt or "comparison" in prompt:
        tasks.append("comparison")
    if "distribution" in prompt or "spread" in prompt:
        tasks.append("distribution")
    if "relationship" in prompt or "correlation" in prompt:
        tasks.append("relationship")
    if not tasks:
        tasks = ["comparison"]  # default
    return tasks

def create_chart(df, task):
    fig, ax = plt.subplots()

    num_cols = df.select_dtypes(include="number").columns
    cat_cols = df.select_dtypes(exclude="number").columns

    if len(cat_cols) == 0:
        cat_cols = df.columns[:1]

    if task == "trend":
        ax.plot(df[cat_cols[0]], df[num_cols[0]], marker="o")
        ax.set_title("Trend Analysis")

    elif task == "comparison":
        ax.bar(df[cat_cols[0]], df[num_cols[0]])
        ax.set_title("Comparison Analysis")

    elif task == "distribution":
        ax.hist(df[num_cols[0]], bins=5)
        ax.set_title("Distribution Analysis")

    elif task == "relationship" and len(num_cols) > 1:
        ax.scatter(df[num_cols[0]], df[num_cols[1]])
        ax.set_title("Relationship Analysis")

    return fig

if uploaded:
    df = pd.read_csv(uploaded)
    st.subheader("Dataset Preview")
    st.dataframe(df)

    prompt = st.text_input("Enter your request",
                           placeholder="Example: Show trend and relationship")

    if st.button("Generate"):
        tasks = detect_tasks(prompt)

        st.success(f"Detected Analyses: {', '.join(tasks).title()}")

        for task in tasks:
            fig = create_chart(df, task)
            st.pyplot(fig)

            # Save PNG
            filename = f"{task}_chart.png"
            fig.savefig(filename, bbox_inches="tight")

            with open(filename, "rb") as f:
                st.download_button(
                    label=f"Download {task.title()} Chart (PNG)",
                    data=f,
                    file_name=filename,
                    mime="image/png"
                )

        st.info("Charts generated automatically from your natural language prompt.")
