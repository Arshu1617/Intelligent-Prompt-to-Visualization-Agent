import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(layout="wide")
st.title("📊 Inventory Analytics Dashboard")

# -----------------------------
# Upload CSV or Excel
# -----------------------------
file = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx"])

if file:
    if file.name.endswith(".xlsx"):
        df = pd.read_excel(file)
    else:
        df = pd.read_csv(file)
else:
    df = pd.read_csv("product_inventory_prices.csv")
    st.info("Using default dataset.")

df.columns = df.columns.str.strip()

# -----------------------------
# Editable Table
# -----------------------------
st.subheader("✏️ Edit Inventory Data")
edited_df = st.data_editor(df, num_rows="dynamic")

# Detect columns automatically
category_col = [c for c in edited_df.columns if "category" in c.lower()][0]
price_col = [c for c in edited_df.columns if "price" in c.lower()][0]
product_col = [c for c in edited_df.columns if "product" in c.lower()][0]
reorder_col = [c for c in edited_df.columns if "reorder" in c.lower()][0]

# -----------------------------
# KPI SUMMARY
# -----------------------------
st.subheader("📌 Key Metrics")

col1, col2, col3 = st.columns(3)
col1.metric("Total Products", len(edited_df))
col2.metric("Average Price", round(edited_df[price_col].mean(), 2))
col3.metric("Low Stock Items", len(edited_df[edited_df[reorder_col] < 20]))

# -----------------------------
# Low Stock Alert
# -----------------------------
low_stock = edited_df[edited_df[reorder_col] < 20]
if not low_stock.empty:
    st.warning("⚠️ Products needing restock")
    st.dataframe(low_stock)

# -----------------------------
# Create Smaller Charts
# -----------------------------
st.subheader("📊 Visual Insights")

colA, colB, colC = st.columns(3)

# PIE — Category
with colA:
    fig1, ax1 = plt.subplots(figsize=(3,3))
    counts = edited_df[category_col].value_counts()
    ax1.pie(counts, labels=counts.index, autopct="%1.1f%%")
    ax1.set_title("Category")
    st.pyplot(fig1)

# PIE — Price Range
with colB:

    # Convert price column safely to numbers
    edited_df[price_col] = pd.to_numeric(edited_df[price_col], errors="coerce")

    # Replace missing values with 0 (important for new rows)
    edited_df[price_col] = edited_df[price_col].fillna(0)

    # Safe price range function
    def price_range(price):
        if price <= 500:
            return "0–500"
        elif price <= 1000:
            return "500–1000"
        else:
            return "1000+"

    edited_df["Price Range"] = edited_df[price_col].apply(price_range)

    counts = edited_df["Price Range"].value_counts()

    fig2, ax2 = plt.subplots(figsize=(3,3))
    ax2.pie(counts, labels=counts.index, autopct="%1.1f%%")
    ax2.set_title("Price Range")
    st.pyplot(fig2)


# BAR — Reorder Level
with colC:
    fig3, ax3 = plt.subplots(figsize=(4,3))
    ax3.bar(edited_df[product_col], edited_df[reorder_col])
    ax3.set_title("Reorder Level")
    plt.xticks(rotation=45)
    st.pyplot(fig3)

# -----------------------------
# Download Updated Dataset
# -----------------------------
st.subheader("⬇️ Download Updated Data")

csv = edited_df.to_csv(index=False).encode("utf-8")
st.download_button("Download Edited CSV", csv, "updated_inventory.csv")

st.success("Dashboard updates instantly as you edit data.")
