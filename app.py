import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="Retail Dashboard", layout="wide")

st.title("📊 Retail Sales Dashboard")

# -----------------------------
# LOAD DATA
# -----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("retail_data.csv")
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["Year"] = df["order_date"].dt.year
    df["Profit Margin"] = df["profit"] / df["sales"]
    return df

df = load_data()

# -----------------------------
# SIDEBAR FILTERS
# -----------------------------
st.sidebar.header("🔎 Filters")

region = st.sidebar.multiselect(
    "Select Store Region",
    df["store_region"].unique(),
    default=df["store_region"].unique()
)

category = st.sidebar.multiselect(
    "Select Product Category",
    df["product_category"].unique(),
    default=df["product_category"].unique()
)

date_range = st.sidebar.date_input(
    "Select Date Range",
    [df["order_date"].min(), df["order_date"].max()]
)

# Apply Filters
filtered_df = df[
    (df["store_region"].isin(region)) &
    (df["product_category"].isin(category)) &
    (df["order_date"] >= pd.to_datetime(date_range[0])) &
    (df["order_date"] <= pd.to_datetime(date_range[1]))
]

# -----------------------------
# KPI SECTION
# -----------------------------
total_sales = filtered_df["sales"].sum()
total_profit = filtered_df["profit"].sum()
total_quantity = filtered_df["quantity"].sum()
total_orders = filtered_df["order_id"].nunique()
profit_margin = total_profit / total_sales

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("💰 Total Sales", f"${total_sales:,.2f}")
col2.metric("📦 Total Orders", f"{total_orders:,}")
col3.metric("📈 Total Profit", f"${total_profit:,.2f}")
col4.metric("📊 Total Quantity", f"{total_quantity:,}")
col5.metric("📉 Profit Margin %", f"{profit_margin:.2%}")

st.divider()

# -----------------------------
# SALES BY YEAR
# -----------------------------
sales_year = filtered_df.groupby("Year")["sales"].sum().reset_index()
fig_year = px.line(sales_year, x="Year", y="sales",
                   markers=True,
                   title="Total Sales by Year")
st.plotly_chart(fig_year, use_container_width=True)

# -----------------------------
# SALES BY CATEGORY
# -----------------------------
col1, col2 = st.columns(2)

sales_cat = filtered_df.groupby("product_category")["sales"].sum().reset_index()
fig_cat = px.bar(sales_cat,
                 x="product_category",
                 y="sales",
                 title="Total Sales by Product Category")
col1.plotly_chart(fig_cat, use_container_width=True)

# Pie Chart
fig_pie = px.pie(sales_cat,
                 names="product_category",
                 values="sales",
                 title="Sales % Contribution by Category")
col2.plotly_chart(fig_pie, use_container_width=True)

# -----------------------------
# SALES BY REGION
# -----------------------------
sales_region = filtered_df.groupby("store_region")["sales"].sum().reset_index()
fig_region = px.bar(sales_region,
                    x="store_region",
                    y="sales",
                    title="Total Sales by Store Region")
st.plotly_chart(fig_region, use_container_width=True)

# -----------------------------
# TOP 10 PRODUCTS
# -----------------------------
top_products = filtered_df.groupby("product_name")["sales"].sum().nlargest(10).reset_index()

fig_products = px.bar(top_products,
                      x="sales",
                      y="product_name",
                      orientation="h",
                      title="Top 10 Products by Sales")
st.plotly_chart(fig_products, use_container_width=True)

# -----------------------------
# SALES VS PROFIT
# -----------------------------
fig_scatter = px.scatter(filtered_df,
                         x="sales",
                         y="profit",
                         color="product_category",
                         title="Sales vs Profit")
st.plotly_chart(fig_scatter, use_container_width=True)

# -----------------------------
# PROFIT & SALES BY CATEGORY
# -----------------------------
profit_cat = filtered_df.groupby("product_category")[["sales", "profit"]].sum().reset_index()

fig_combo = go.Figure()

fig_combo.add_trace(go.Bar(
    x=profit_cat["product_category"],
    y=profit_cat["sales"],
    name="Total Sales"
))

fig_combo.add_trace(go.Bar(
    x=profit_cat["product_category"],
    y=profit_cat["profit"],
    name="Total Profit"
))

fig_combo.update_layout(
    barmode="group",
    title="Total Sales & Profit by Category"
)

st.plotly_chart(fig_combo, use_container_width=True)

# -----------------------------
# MAP VISUAL (Region-wise Sales)
# -----------------------------
region_map = filtered_df.groupby("store_region")["sales"].sum().reset_index()

fig_map = px.choropleth(
    region_map,
    locations="store_region",
    locationmode="USA-states",
    color="sales",
    title="Sales by Region (Map)"
)

st.plotly_chart(fig_map, use_container_width=True)

# -----------------------------
# YEARLY PROFIT & COUNT
# -----------------------------
year_profit = filtered_df.groupby("Year").agg({
    "profit": "sum",
    "order_id": "count"
}).reset_index()

fig_year2 = px.bar(year_profit,
                   x="Year",
                   y="profit",
                   title="Total Profit by Year")
st.plotly_chart(fig_year2, use_container_width=True)

st.dataframe(filtered_df)
