import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from data_generator import generate_orders, generate_inventory

st.set_page_config(
    page_title="Supply Chain Dashboard",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_data():
    return generate_orders(), generate_inventory()


orders, inventory = load_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.title("Filters")

suppliers = ["All"] + sorted(orders["supplier"].unique().tolist())
sel_supplier = st.sidebar.selectbox("Supplier", suppliers)

categories = ["All"] + sorted(orders["category"].unique().tolist())
sel_category = st.sidebar.selectbox("Category", categories)

warehouses = ["All"] + sorted(orders["warehouse"].unique().tolist())
sel_warehouse = st.sidebar.selectbox("Warehouse", warehouses)

date_min = orders["date"].min().date()
date_max = orders["date"].max().date()
sel_dates = st.sidebar.date_input("Date Range", value=(date_min, date_max),
                                   min_value=date_min, max_value=date_max)

# ── Filter data ───────────────────────────────────────────────────────────────
df = orders.copy()
if sel_supplier != "All":
    df = df[df["supplier"] == sel_supplier]
if sel_category != "All":
    df = df[df["category"] == sel_category]
if sel_warehouse != "All":
    df = df[df["warehouse"] == sel_warehouse]
if len(sel_dates) == 2:
    df = df[(df["date"].dt.date >= sel_dates[0]) & (df["date"].dt.date <= sel_dates[1])]

inv = inventory.copy()
if sel_category != "All":
    inv = inv[inv["category"] == sel_category]
if sel_warehouse != "All":
    inv = inv[inv["warehouse"] == sel_warehouse]

# ── Header ────────────────────────────────────────────────────────────────────
st.title("📦 Supply Chain Operations Dashboard")
st.caption(f"Showing {len(df):,} orders · {len(inv):,} SKUs")

# ── KPI Cards ─────────────────────────────────────────────────────────────────
otd = df["on_time"].mean() * 100 if len(df) else 0
fill_rate = df["fill_rate"].mean() * 100 if len(df) else 0
perfect_order = df["perfect_order"].mean() * 100 if len(df) else 0
avg_lead_time = df["actual_days"].mean() if len(df) else 0
total_spend = df["total_cost"].sum() if len(df) else 0
defect_rate = df["defect_rate"].mean() * 100 if len(df) else 0
stockouts = int((inv["units_on_hand"] == 0).sum())
below_reorder = int(inv["below_reorder"].sum())

c1, c2, c3, c4 = st.columns(4)
c1.metric("On-Time Delivery", f"{otd:.1f}%", f"{otd - 85:.1f}% vs 85% target")
c2.metric("Order Fill Rate", f"{fill_rate:.1f}%", f"{fill_rate - 95:.1f}% vs 95% target")
c3.metric("Perfect Order Rate", f"{perfect_order:.1f}%")
c4.metric("Avg Lead Time", f"{avg_lead_time:.1f} days")

c5, c6, c7, c8 = st.columns(4)
c5.metric("Total Spend", f"${total_spend:,.0f}")
c6.metric("Avg Defect Rate", f"{defect_rate:.2f}%")
c7.metric("Stockouts", stockouts, delta_color="inverse")
c8.metric("Below Reorder Point", below_reorder, delta_color="inverse")

st.divider()

# ── Charts Row 1 ─────────────────────────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("On-Time Delivery Trend")
    if len(df):
        monthly = df.groupby("month").agg(otd=("on_time", "mean")).reset_index()
        monthly["otd_pct"] = monthly["otd"] * 100
        fig = px.line(monthly, x="month", y="otd_pct", markers=True,
                      labels={"otd_pct": "OTD %", "month": "Month"},
                      color_discrete_sequence=["#1f77b4"])
        fig.add_hline(y=85, line_dash="dot", line_color="red", annotation_text="85% Target")
        fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig, use_container_width=True)

with col_b:
    st.subheader("Supplier On-Time Performance")
    if len(df):
        sup = df.groupby("supplier").agg(otd=("on_time", "mean")).reset_index()
        sup["otd_pct"] = (sup["otd"] * 100).round(1)
        fig2 = px.bar(sup.sort_values("otd_pct"), x="otd_pct", y="supplier",
                      orientation="h", labels={"otd_pct": "On-Time %", "supplier": ""},
                      color="otd_pct", color_continuous_scale="Blues", text="otd_pct")
        fig2.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig2.update_layout(margin=dict(l=0, r=0, t=10, b=0), coloraxis_showscale=False)
        st.plotly_chart(fig2, use_container_width=True)

# ── Charts Row 2 ─────────────────────────────────────────────────────────────
col_c, col_d = st.columns(2)

with col_c:
    st.subheader("Monthly Spend by Category")
    if len(df):
        spend = df.groupby(["month", "category"])["total_cost"].sum().reset_index()
        fig3 = px.bar(spend, x="month", y="total_cost", color="category",
                      labels={"total_cost": "Spend ($)", "month": "Month"},
                      color_discrete_sequence=px.colors.qualitative.Set2)
        fig3.update_layout(margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig3, use_container_width=True)

with col_d:
    st.subheader("Lead Time Distribution")
    if len(df):
        fig4 = px.histogram(df, x="actual_days", color="on_time",
                             labels={"actual_days": "Lead Time (days)", "on_time": "On Time"},
                             color_discrete_map={True: "#2ca02c", False: "#d62728"},
                             nbins=20, barmode="overlay", opacity=0.75)
        fig4.update_layout(margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig4, use_container_width=True)

# ── Inventory ─────────────────────────────────────────────────────────────────
st.divider()
st.subheader("Inventory Health")

col_e, col_f = st.columns(2)

with col_e:
    st.markdown("**Warehouse Utilization**")
    wh = inv.groupby("warehouse").agg(
        on_hand=("units_on_hand", "sum"),
        capacity=("max_capacity", "sum"),
    ).reset_index()
    wh["utilization_pct"] = (wh["on_hand"] / wh["capacity"] * 100).round(1)
    fig5 = px.bar(wh, x="warehouse", y="utilization_pct",
                  color="utilization_pct", color_continuous_scale="RdYlGn_r",
                  labels={"utilization_pct": "Utilization %", "warehouse": ""},
                  text="utilization_pct")
    fig5.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig5.add_hline(y=80, line_dash="dot", line_color="red", annotation_text="80% Alert")
    fig5.update_layout(margin=dict(l=0, r=0, t=10, b=0), coloraxis_showscale=False)
    st.plotly_chart(fig5, use_container_width=True)

with col_f:
    st.markdown("**Inventory Value by Category**")
    cat_inv = inv.groupby("category")["inventory_value"].sum().reset_index()
    fig6 = px.pie(cat_inv, values="inventory_value", names="category",
                  color_discrete_sequence=px.colors.qualitative.Set2, hole=0.4)
    fig6.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig6, use_container_width=True)

# ── SKU Alerts ────────────────────────────────────────────────────────────────
st.divider()
st.subheader("SKUs Requiring Attention")
alerts = inv[inv["below_reorder"]].sort_values("days_of_supply")[
    ["sku", "category", "warehouse", "units_on_hand", "reorder_point", "days_of_supply"]
].head(20)
if len(alerts):
    st.dataframe(alerts.reset_index(drop=True), use_container_width=True)
else:
    st.success("All SKUs are above reorder point.")

with st.expander("View Raw Order Data"):
    st.dataframe(
        df[["order_id", "date", "supplier", "category", "warehouse",
            "quantity_ordered", "quantity_received", "fill_rate",
            "actual_days", "promised_days", "on_time", "defect_rate", "total_cost"]]
        .reset_index(drop=True),
        use_container_width=True,
    )
