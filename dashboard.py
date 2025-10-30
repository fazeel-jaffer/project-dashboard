import streamlit as st
import pandas as pd
import plotly.express as px
import os
from glob import glob

# --- Dashboard Config ---
st.set_page_config(page_title="📊 Multi-CSV Dashboard", layout="wide")
st.title("📊 Multi-CSV Data Dashboard")
st.markdown("### Explore and visualize multiple CSV datasets interactively")

DATA_FOLDER = "data"

@st.cache_data
def load_csv_files():
    """Load all CSV files from the data directory."""
    csv_files = glob(os.path.join(DATA_FOLDER, "*.csv"))
    data_dict = {}
    for file in csv_files:
        name = os.path.basename(file)
        try:
            df = pd.read_csv(file)
            data_dict[name] = df
        except Exception as e:
            st.warning(f"⚠️ Could not read {name}: {e}")
    return data_dict

# Load data
data_files = load_csv_files()

if not data_files:
    st.error("No CSV files found in 'data/' folder.")
    st.stop()

# File selection
selected_file = st.selectbox("📁 Select a data file", list(data_files.keys()))
df = data_files[selected_file]

st.subheader(f"📄 **{selected_file}** — Overview")

# Display column info
with st.expander("📋 Columns & Sample Data", expanded=True):
    st.write("**Columns:**", list(df.columns))
    st.dataframe(df.head(10))

# --- Data Distributions ---
st.subheader("📊 Column Distributions")

num_cols = df.select_dtypes(include=['int64', 'float64']).columns
cat_cols = df.select_dtypes(include=['object']).columns

if len(num_cols) > 0:
    st.write("### Numerical Columns")
    col1, col2 = st.columns(2)
    for i, col in enumerate(num_cols):
        fig = px.histogram(df, x=col, title=f"Distribution of {col}", marginal="box", nbins=30)
        (col1 if i % 2 == 0 else col2).plotly_chart(fig, use_container_width=True)

if len(cat_cols) > 0:
    st.write("### Categorical Columns")
    for col in cat_cols:
        value_counts = df[col].value_counts().reset_index()
        value_counts.columns = [col, "Count"]
        value_counts = value_counts.dropna(subset=[col])

        if not value_counts.empty:
            fig = px.bar(
                value_counts,
                x=col,
                y="Count",
                title=f"Category Distribution - {col}",
                text_auto=True
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning(f"No valid data for column '{col}'.")


# --- Search Functionality ---
st.subheader("🔍 Search Within Data")

search_col = st.selectbox("Select column to search in:", df.columns)
search_val = st.text_input("Enter search term:")

if search_val:
    filtered_df = df[df[search_col].astype(str).str.contains(search_val, case=False, na=False)]
    st.write(f"### Results for '{search_val}' in column '{search_col}':")
    st.dataframe(filtered_df)
else:
    st.info("Enter a value to search within the selected column.")

# --- Upload New File ---
st.markdown("---")
st.subheader("📤 Upload New CSV File")
uploaded_file = st.file_uploader("Upload a CSV to add it to the dashboard", type=["csv"])
if uploaded_file:
    save_path = os.path.join(DATA_FOLDER, uploaded_file.name)
    with open(save_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    st.success(f"✅ Uploaded and saved as {uploaded_file.name}. Refresh to see it in the list.")
