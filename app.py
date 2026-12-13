import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Page configuration
st.set_page_config(page_title="Food Delivery Dashboard", layout="wide")

st.title("🍔 Food Delivery Data Analysis Dashboard")
st.markdown("Interactive dashboard built from the Colab Food Delivery project.")

# File uploader in sidebar (with fallback to default local file)
st.sidebar.header("Data Source")
uploaded_file = st.sidebar.file_uploader("Upload 'food delivery.csv'", type=["csv"])

@st.cache_data
def load_and_clean_data(file):
    df = pd.read_csv(file)
    
    # Standardize text casing (e.g., 'karachi' -> 'Karachi')
    if 'City' in df.columns:
        df['City'] = df['City'].astype(str).str.strip().str.title()
        
    # Fill missing values matching your Colab logic
    if 'Order_Amount' in df.columns:
        df['Order_Amount'] = df['Order_Amount'].fillna(df['Order_Amount'].mean())
    if 'Delivery_Min' in df.columns:
        df['Delivery_Min'] = df['Delivery_Min'].fillna(df['Delivery_Min'].median())
        
    # Drop duplicate rows
    df.drop_duplicates(inplace=True)
    return df

# Load data
try:
    if uploaded_file is not None:
        data = load_and_clean_data(uploaded_file)
    else:
        data = load_and_clean_data("food delivery.csv")
except FileNotFoundError:
    st.warning("Please upload `food delivery.csv` using the sidebar to view the dashboard.")
    st.stop()

# Sidebar Filters
st.sidebar.header("Filters")
selected_cities = st.sidebar.multiselect(
    "Select City",
    options=data["City"].unique(),
    default=data["City"].unique()
)

selected_slots = st.sidebar.multiselect(
    "Select Time Slot",
    options=data["Time_Slot"].unique(),
    default=data["Time_Slot"].unique()
)

filtered_data = data[
    (data["City"].isin(selected_cities)) & 
    (data["Time_Slot"].isin(selected_slots))
]

# Key Performance Metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Orders", len(filtered_data))
col2.metric("Avg Delivery Time (Min)", f"{filtered_data['Delivery_Min'].mean():.1f}")
col3.metric("Avg Order Amount", f"{filtered_data['Order_Amount'].mean():.0f}")
delivered_rate = (filtered_data["Status"] == "Delivered").mean() * 100 if len(filtered_data) > 0 else 0
col4.metric("Delivery Success Rate", f"{delivered_rate:.1f}%")

st.divider()

# Visualizations (Matching your Colab plots)
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Delivery Time vs. Order Amount")
    fig1, ax1 = plt.subplots(figsize=(6, 4))
    ax1.scatter(
        filtered_data["Order_Amount"],
        filtered_data["Delivery_Min"],
        color="darkgreen",
        alpha=0.5
    )
    ax1.set_xlabel("Order Amount")
    ax1.set_ylabel("Delivery Time (Min)")
    ax1.set_title("Delivery_Min vs Order_Amount")
    ax1.grid(True, linestyle="--", alpha=0.3)
    st.pyplot(fig1)

with chart_col2:
    st.subheader("Orders per Time Slot (by Status)")
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    sns.countplot(data=filtered_data, x="Time_Slot", hue="Status", ax=ax2)
    ax2.set_title("Orders per Time Slot (Categorized by Status)")
    ax2.set_xlabel("Time Slot")
    ax2.set_ylabel("Order Count")
    ax2.legend(title="Status")
    st.pyplot(fig2)

st.divider()

# Data Preview & Summary Stats
with st.expander("View Cleaned Dataset & Summary Statistics"):
    st.write("**Cleaned Data Preview**")
    st.dataframe(filtered_data, use_container_width=True)
    st.write("**Statistical Summary**")
    st.dataframe(filtered_data.describe(), use_container_width=True)
