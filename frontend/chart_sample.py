import streamlit as st
import pandas as pd

st.set_page_config(page_title="Big Data Dashboard", layout="wide")
st.title("📊 High-Performance CSV Charting")

@st.cache_data
def load_data():
    df = pd.read_csv("data/stress_test_data_10m.csv")
    # Convert date string to actual datetime objects for better sorting
    df["Date"] = pd.to_datetime(df["Date"])
    return df

try:
    df = load_data()
    st.success(f"Successfully loaded {len(df):,} rows from the CSV file!")

    # Sidebar Filter Controls
    st.sidebar.header("Filter Options")
    selected_region = st.sidebar.selectbox("Select Region", options=["All"] + list(df["Region"].unique()))
    
    # Apply filtering based on sidebar selection
    filtered_df = df if selected_region == "All" else df[df["Region"] == selected_region]

    # Create two side-by-side visual columns
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 Monthly Sales Trend (Aggregated)")
        # FIX: Grouping 175k rows by month so the line chart doesn't crash your browser
        monthly_data = filtered_df.groupby(filtered_df["Date"].dt.to_period("M"))[["Sales", "Expenses"]].sum()
        monthly_data.index = monthly_data.index.to_timestamp() # Convert period back to date format
        st.line_chart(monthly_data)

    with col2:
        st.subheader("🛍️ Total Revenue by Product Category")
        # FIX: Grouping by discrete categories for a clean bar graph summary
        product_data = filtered_df.groupby("Product")["Sales"].sum()
        st.bar_chart(product_data)

    # Preview a small snippet of the raw data
    st.subheader("📋 Data Sample Snapshot (First 5 Rows)")
    st.dataframe(filtered_df.head(5))

except FileNotFoundError:
    st.error("Error: Please make sure 'stress_test_data_10mb.csv' is saved in this exact folder.")
