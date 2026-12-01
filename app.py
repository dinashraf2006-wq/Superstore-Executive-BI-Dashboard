from pathlib import Path
import io
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Superstore Executive BI", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "Sample - Superstore.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")
    for col in ["Sales", "Profit", "Quantity", "Discount"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["Order Date", "Sales", "Profit"])
    df["Order Year-Month"] = df["Order Date"].dt.to_period("M").astype(str)
    return df

df = load_data()

st.title("📊 Superstore Executive BI Dashboard")
st.caption("Interactive sales, profitability, product and customer performance analysis")

with st.sidebar:
    st.header("Dashboard Filters")
    regions = st.multiselect("Region", sorted(df["Region"].dropna().unique()), default=sorted(df["Region"].dropna().unique()))
    categories = st.multiselect("Category", sorted(df["Category"].dropna().unique()), default=sorted(df["Category"].dropna().unique()))
    segments = st.multiselect("Customer Segment", sorted(df["Segment"].dropna().unique()), default=sorted(df["Segment"].dropna().unique()))
    ship_modes = st.multiselect("Ship Mode", sorted(df["Ship Mode"].dropna().unique()), default=sorted(df["Ship Mode"].dropna().unique()))
    min_date, max_date = df["Order Date"].min().date(), df["Order Date"].max().date()
    date_range = st.date_input("Order Date Range", value=(min_date, max_date), min_value=min_date, max_value=max_date)

filtered = df[
    df["Region"].isin(regions)
    & df["Category"].isin(categories)
    & df["Segment"].isin(segments)
    & df["Ship Mode"].isin(ship_modes)
]
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1]) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
    filtered = filtered[filtered["Order Date"].between(start_date, end_date)]

if filtered.empty:
    st.warning("No records match the selected filters. Please widen your filter selection.")
    st.stop()

total_sales = filtered["Sales"].sum()
total_profit = filtered["Profit"].sum()
orders = filtered["Order ID"].nunique()
quantity = filtered["Quantity"].sum()
profit_margin = (total_profit / total_sales * 100) if total_sales else 0

# KPIs with comparison to the previous equal-length period in the full dataset.
period_days = max(1, (filtered["Order Date"].max() - filtered["Order Date"].min()).days + 1)
prev_end = filtered["Order Date"].min() - pd.Timedelta(seconds=1)
prev_start = prev_end - pd.Timedelta(days=period_days)
previous = df[(df["Order Date"] >= prev_start) & (df["Order Date"] <= prev_end)]
prev_sales = previous["Sales"].sum()
prev_profit = previous["Profit"].sum()

def delta(current, prior):
    if prior == 0:
        return "N/A"
    return f"{((current-prior)/abs(prior))*100:+.1f}% vs previous period"

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Sales", f"${total_sales:,.0f}", delta(total_sales, prev_sales))
k2.metric("Total Profit", f"${total_profit:,.0f}", delta(total_profit, prev_profit))
k3.metric("Orders", f"{orders:,}")
k4.metric("Units Sold", f"{quantity:,}")
k5.metric("Profit Margin", f"{profit_margin:.1f}%")

st.divider()
left, right = st.columns(2)

with left:
    st.subheader("Sales Trend Over Time")
    trend = filtered.groupby("Order Year-Month", as_index=False)["Sales"].sum()
    fig = px.line(trend, x="Order Year-Month", y="Sales", markers=True,
                  labels={"Order Year-Month":"Order Month", "Sales":"Sales ($)"})
    fig.update_layout(margin=dict(l=10,r=10,t=25,b=10), xaxis_title=None)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Sales by Region")
    region_sales = filtered.groupby("Region", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
    fig = px.bar(region_sales, x="Region", y="Sales", color="Region",
                 labels={"Sales":"Sales ($)"})
    fig.update_layout(showlegend=False, margin=dict(l=10,r=10,t=25,b=10), xaxis_title=None)
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Profit by Category and Sub-Category")
    cat_profit = filtered.groupby(["Category","Sub-Category"], as_index=False)["Profit"].sum()
    fig = px.bar(cat_profit, x="Sub-Category", y="Profit", color="Category",
                 barmode="group", labels={"Profit":"Profit ($)"})
    fig.update_layout(margin=dict(l=10,r=10,t=25,b=10), xaxis_title=None)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Discount vs Profit")
    fig = px.scatter(filtered, x="Discount", y="Profit", color="Category",
                     size="Sales", hover_data=["Product Name","Region"],
                     labels={"Discount":"Discount Rate","Profit":"Profit ($)"},
                     opacity=0.65)
    fig.add_hline(y=0, line_dash="dash", line_color="gray")
    fig.update_layout(margin=dict(l=10,r=10,t=25,b=10))
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Automated Business Insights")
best_region = region_sales.iloc[0]
worst_sub = filtered.groupby("Sub-Category")["Profit"].sum().sort_values()
best_cat = filtered.groupby("Category")["Sales"].sum().idxmax()
loss_products = filtered.groupby("Sub-Category")["Profit"].sum().sort_values()
worst_sub_name, worst_sub_profit = loss_products.index[0], loss_products.iloc[0]
high_discount = filtered[filtered["Discount"] >= filtered["Discount"].quantile(0.75)]
high_discount_profit = high_discount["Profit"].sum()
i1, i2, i3 = st.columns(3)
i1.info(f"**Top sales region:** {best_region['Region']} generated ${best_region['Sales']:,.0f} in sales.")
i2.warning(f"**Profitability watchlist:** {worst_sub_name} has the lowest total profit (${worst_sub_profit:,.0f}).")
i3.success(f"**Leading sales category:** {best_cat} is the largest category by sales. Highest-discount quartile profit: ${high_discount_profit:,.0f}.")

st.subheader("Filtered Data")
st.caption(f"Showing {len(filtered):,} rows after applying the filters.")
st.dataframe(filtered, use_container_width=True, hide_index=True)
csv = filtered.to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Download Filtered Data as CSV", data=csv,
                   file_name="superstore_filtered_data.csv", mime="text/csv")
