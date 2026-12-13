import streamlit as st
import pandas as pd
import plotly.express as px

# Page Configuration
st.set_page_config(
    page_title="Food Delivery Operations & Revenue Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional Corporate Styling (Custom CSS - Zero Emojis)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .exec-banner {
        background: linear-gradient(120deg, #0F172A 0%, #1E293B 60%, #0F766E 100%);
        padding: 28px 32px;
        border-radius: 12px;
        color: #F8FAFC;
        margin-bottom: 24px;
        border-left: 6px solid #14B8A6;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.12);
    }
    .exec-banner h1 {
        margin: 0;
        font-size: 1.9rem;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    .exec-banner p {
        margin: 6px 0 0 0;
        font-size: 0.95rem;
        color: #CBD5E1;
    }

    .kpi-box {
        background-color: #FFFFFF;
        padding: 20px 22px;
        border-radius: 10px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    .kpi-accent-1 { border-top: 4px solid #2563EB; }
    .kpi-accent-2 { border-top: 4px solid #0D9488; }
    .kpi-accent-3 { border-top: 4px solid #7C3AED; }
    .kpi-accent-4 { border-top: 4px solid #059669; }

    .kpi-label {
        font-size: 0.8rem;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        margin-bottom: 6px;
    }
    .kpi-number {
        font-size: 1.85rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0;
    }
    .kpi-sub {
        font-size: 0.78rem;
        color: #64748B;
        margin-top: 4px;
    }
</style>
""", unsafe_allow_html=True)

# Executive Header Banner
st.markdown("""
<div class="exec-banner">
    <h1>Food Delivery Operations & Revenue Analytics</h1>
    <p>Executive Performance Dashboard | City-Wise Logistics, Order Value & Fulfillment Insights</p>
</div>
""", unsafe_allow_html=True)

# Sidebar Controls
st.sidebar.markdown("### Data Management")
uploaded_file = st.sidebar.file_uploader("Upload Dataset (CSV)", type=["csv"])

@st.cache_data
def load_and_clean_data(file):
    df = pd.read_csv(file)
    
    # Standardize categorical string columns
    for col in ["City", "Time_Slot", "Status"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.title()
            
    # Impute missing numeric values
    if "Order_Amount" in df.columns:
        df["Order_Amount"] = df["Order_Amount"].fillna(df["Order_Amount"].mean())
    if "Delivery_Min" in df.columns:
        df["Delivery_Min"] = df["Delivery_Min"].fillna(df["Delivery_Min"].median())
        
    df.drop_duplicates(inplace=True)
    return df

# Load dataset automatically from repository or uploaded file
try:
    if uploaded_file is not None:
        data = load_and_clean_data(uploaded_file)
    else:
        data = load_and_clean_data("Food Delivery.csv")
except FileNotFoundError:
    st.error("Dataset 'Food Delivery.csv' was not found. Please upload a valid CSV file via the sidebar.")
    st.stop()

st.sidebar.markdown("---")
st.sidebar.markdown("### Filter Parameters")

selected_cities = st.sidebar.multiselect(
    "City",
    options=sorted(data["City"].unique()),
    default=sorted(data["City"].unique())
)

selected_slots = st.sidebar.multiselect(
    "Time Slot",
    options=sorted(data["Time_Slot"].unique()),
    default=sorted(data["Time_Slot"].unique())
)

selected_status = st.sidebar.multiselect(
    "Order Status",
    options=sorted(data["Status"].unique()),
    default=sorted(data["Status"].unique())
)

filtered_data = data[
    (data["City"].isin(selected_cities)) &
    (data["Time_Slot"].isin(selected_slots)) &
    (data["Status"].isin(selected_status))
]

if filtered_data.empty:
    st.warning("No records match the selected filter criteria. Adjust the sidebar filters to view data.")
    st.stop()

# KPI Summary Row
total_orders = len(filtered_data)
total_revenue = filtered_data["Order_Amount"].sum()
avg_delivery_time = filtered_data["Delivery_Min"].mean()
fulfillment_rate = (filtered_data["Status"] == "Delivered").mean() * 100

k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(f"""
    <div class="kpi-box kpi-accent-1">
        <div class="kpi-label">Total Orders</div>
        <div class="kpi-number">{total_orders:,}</div>
        <div class="kpi-sub">Deduplicated valid records</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi-box kpi-accent-2">
        <div class="kpi-label">Gross Revenue</div>
        <div class="kpi-number">PKR {total_revenue:,.0f}</div>
        <div class="kpi-sub">Avg PKR {filtered_data['Order_Amount'].mean():,.0f} per order</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi-box kpi-accent-3">
        <div class="kpi-label">Avg Delivery Duration</div>
        <div class="kpi-number">{avg_delivery_time:.1f} min</div>
        <div class="kpi-sub">Median: {filtered_data['Delivery_Min'].median():.1f} min</div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class="kpi-box kpi-accent-4">
        <div class="kpi-label">Fulfillment Rate</div>
        <div class="kpi-number">{fulfillment_rate:.1f}%</div>
        <div class="kpi-sub">Completed deliveries</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Structured Analytical Tabs
tab_overview, tab_regional, tab_data = st.tabs([
    "Operational Overview",
    "Regional Performance",
    "Data Explorer & Export"
])

COLOR_PALETTE = ["#1E40AF", "#0D9488", "#7C3AED", "#D97706"]

with tab_overview:
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Delivery Time vs. Order Amount")
        fig_scatter = px.scatter(
            filtered_data,
            x="Order_Amount",
            y="Delivery_Min",
            color="City",
            hover_data=["Order_ID", "Time_Slot", "Status"],
            color_discrete_sequence=COLOR_PALETTE,
            labels={
                "Order_Amount": "Order Amount (PKR)",
                "Delivery_Min": "Delivery Time (Minutes)"
            },
            template="plotly_white"
        )
        fig_scatter.update_traces(marker=dict(size=9, opacity=0.8, line=dict(width=1, color="#FFFFFF")))
        fig_scatter.update_layout(
            height=420,
            margin=dict(l=20, r=20, t=20, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    with col2:
        st.markdown("#### Order Volume by Time Slot and Status")
        slot_summary = filtered_data.groupby(["Time_Slot", "Status"]).size().reset_index(name="Order_Count")
        fig_bar = px.bar(
            slot_summary,
            x="Time_Slot",
            y="Order_Count",
            color="Status",
            barmode="group",
            text="Order_Count",
            color_discrete_map={"Delivered": "#0D9488", "Cancelled": "#DC2626"},
            labels={
                "Time_Slot": "Time Slot",
                "Order_Count": "Number of Orders"
            },
            template="plotly_white"
        )
        fig_bar.update_traces(textposition="outside")
        fig_bar.update_layout(
            height=420,
            margin=dict(l=20, r=20, t=20, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_bar, use_container_width=True)

with tab_regional:
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("#### Revenue Contribution by City")
        city_revenue = filtered_data.groupby("City")["Order_Amount"].sum().reset_index()
        fig_donut = px.pie(
            city_revenue,
            names="City",
            values="Order_Amount",
            hole=0.5,
            color_discrete_sequence=COLOR_PALETTE
        )
        fig_donut.update_traces(textinfo="percent+label", textposition="inside")
        fig_donut.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=20, b=20),
            showlegend=False
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with col4:
        st.markdown("#### Delivery Time Distribution Across Cities")
        fig_box = px.box(
            filtered_data,
            x="City",
            y="Delivery_Min",
            color="City",
            color_discrete_sequence=COLOR_PALETTE,
            labels={
                "City": "City",
                "Delivery_Min": "Delivery Time (Minutes)"
            },
            template="plotly_white"
        )
        fig_box.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=20, b=20),
            showlegend=False
        )
        st.plotly_chart(fig_box, use_container_width=True)

with tab_data:
    st.markdown("#### Cleaned Dataset Records")
    st.dataframe(
        filtered_data.style.format({
            "Delivery_Min": "{:.1f}",
            "Order_Amount": "{:,.2f}"
        }),
        use_container_width=True
    )
    
    st.markdown("#### Descriptive Statistics")
    st.dataframe(
        filtered_data[["Delivery_Min", "Order_Amount"]].describe().T.style.format("{:,.2f}"),
        use_container_width=True
    )
    
    csv_export = filtered_data.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Export Filtered Data (CSV)",
        data=csv_export,
        file_name="food_delivery_cleaned_export.csv",
        mime="text/csv"
    )
