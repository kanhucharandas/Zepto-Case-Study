import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Zepto Analytics Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin: 5px 0;
    }
    .metric-value { font-size: 2rem; font-weight: 700; }
    .metric-label { font-size: 0.85rem; opacity: 0.9; }
    .section-header {
        font-size: 1.3rem; font-weight: 600;
        color: #4B0082; margin: 20px 0 10px 0;
        border-left: 4px solid #667eea; padding-left: 10px;
    }
    [data-testid="stMetricValue"] { font-size: 1.8rem !important; }
</style>
""", unsafe_allow_html=True)

# ── Load Data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    xl = pd.ExcelFile("Zepto_Dataset.xlsx")
    customer    = xl.parse("customer")
    product     = xl.parse("product")
    order       = xl.parse("order")
    transaction = xl.parse("transaction")
    rating      = xl.parse("rating")
    delivery    = xl.parse("delivery")

    # Convert dates
    customer["created_date"] = pd.to_datetime(customer["created_date"], origin="1899-12-30", unit="D")
    order["order_date"]      = pd.to_datetime(order["order_date"],      origin="1899-12-30", unit="D")

    # Master table
    master = (
        transaction
        .merge(order,    on="order_id",    how="left")
        .merge(customer, on="customer_id", how="left")
        .merge(product,  on="product_id",  how="left")
        .merge(delivery, on="order_id",    how="left")
        .merge(rating,   on="order_id",    how="left")
    )
    return customer, product, order, transaction, rating, delivery, master

customer, product, order, transaction, rating, delivery, master = load_data()

# ── Sidebar Filters ───────────────────────────────────────────────────────────
st.sidebar.image(
    "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c3/Zepto_logo_%282022%29.svg/320px-Zepto_logo_%282022%29.svg.png",
    width=160
)
st.sidebar.title("🔍 Filters")

cities    = ["All"] + sorted(customer["city"].dropna().unique())
sel_city  = st.sidebar.selectbox("City", cities)

categories = ["All"] + sorted(product["category"].dropna().unique())
sel_cat   = st.sidebar.selectbox("Product Category", categories)

min_d, max_d = master["order_date"].min(), master["order_date"].max()
date_range = st.sidebar.date_input("Order Date Range", [min_d, max_d], min_value=min_d, max_value=max_d)

payment_modes = ["All"] + sorted(master["payment_mode"].dropna().unique())
sel_pay = st.sidebar.selectbox("Payment Mode", payment_modes)

# Apply filters
df = master.copy()
if sel_city  != "All": df = df[df["city"] == sel_city]
if sel_cat   != "All": df = df[df["category"] == sel_cat]
if sel_pay   != "All": df = df[df["payment_mode"] == sel_pay]
if len(date_range) == 2:
    df = df[(df["order_date"] >= pd.Timestamp(date_range[0])) &
            (df["order_date"] <= pd.Timestamp(date_range[1]))]

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🛒 Zepto Analytics Dashboard")
st.caption("Quick-commerce performance across sales, customers, delivery & products")
st.divider()

# ── KPI Row ───────────────────────────────────────────────────────────────────
total_revenue  = df["amount"].sum()
total_orders   = df["order_id"].nunique()
avg_order_val  = total_revenue / total_orders if total_orders else 0
total_customers= df["customer_id"].nunique()
avg_rating     = df["rating"].mean()
avg_delivery   = df["delivery_time_mins"].mean()

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("💰 Total Revenue",    f"₹{total_revenue:,.0f}")
k2.metric("📦 Total Orders",     f"{total_orders:,}")
k3.metric("🛍️ Avg Order Value",  f"₹{avg_order_val:,.1f}")
k4.metric("👥 Unique Customers", f"{total_customers:,}")
k5.metric("⭐ Avg Rating",       f"{avg_rating:.2f}/5")
k6.metric("🚴 Avg Delivery (min)",f"{avg_delivery:.1f}")

st.divider()

# ═══ TAB LAYOUT ══════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📈 Sales Overview", "👥 Customer Insights", "📦 Product Analysis",
     "🚴 Delivery Performance", "⭐ Ratings & Reviews"]
)

# ─── TAB 1: Sales Overview ───────────────────────────────────────────────────
with tab1:
    st.markdown('<div class="section-header">Revenue Trend & Order Volume</div>', unsafe_allow_html=True)

    rev_trend = (
        df.groupby(df["order_date"].dt.to_period("M"))
        .agg(Revenue=("amount","sum"), Orders=("order_id","nunique"))
        .reset_index()
    )
    rev_trend["order_date"] = rev_trend["order_date"].dt.to_timestamp()

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=rev_trend["order_date"], y=rev_trend["Revenue"],
                         name="Revenue (₹)", marker_color="#667eea"), secondary_y=False)
    fig.add_trace(go.Scatter(x=rev_trend["order_date"], y=rev_trend["Orders"],
                             name="Orders", line=dict(color="#ff6b6b", width=2)),
                  secondary_y=True)
    fig.update_layout(title="Monthly Revenue & Orders", height=380,
                      legend=dict(orientation="h", y=1.1))
    fig.update_yaxes(title_text="Revenue (₹)", secondary_y=False)
    fig.update_yaxes(title_text="Order Count",  secondary_y=True)
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="section-header">Revenue by Payment Mode</div>', unsafe_allow_html=True)
        pay = df.groupby("payment_mode")["amount"].sum().reset_index()
        fig2 = px.pie(pay, values="amount", names="payment_mode",
                      color_discrete_sequence=px.colors.sequential.Purpor,
                      hole=0.45)
        fig2.update_layout(height=320)
        st.plotly_chart(fig2, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Revenue by Order Status</div>', unsafe_allow_html=True)
        status = df.groupby("order_status")["amount"].sum().reset_index().sort_values("amount")
        fig3 = px.bar(status, x="amount", y="order_status", orientation="h",
                      color="amount", color_continuous_scale="Purpor",
                      labels={"amount":"Revenue (₹)", "order_status":"Status"})
        fig3.update_layout(height=320, coloraxis_showscale=False)
        st.plotly_chart(fig3, use_container_width=True)

    st.markdown('<div class="section-header">City-wise Revenue</div>', unsafe_allow_html=True)
    city_rev = df.groupby("city")["amount"].sum().reset_index().sort_values("amount", ascending=False).head(12)
    fig4 = px.bar(city_rev, x="city", y="amount",
                  color="amount", color_continuous_scale="Viridis",
                  labels={"amount":"Revenue (₹)"})
    fig4.update_layout(height=360, coloraxis_showscale=False)
    st.plotly_chart(fig4, use_container_width=True)

# ─── TAB 2: Customer Insights ────────────────────────────────────────────────
with tab2:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="section-header">Gender Distribution</div>', unsafe_allow_html=True)
        gen = df.drop_duplicates("customer_id")["gender"].value_counts().reset_index()
        gen.columns = ["gender","count"]
        fig = px.pie(gen, values="count", names="gender",
                     color_discrete_sequence=["#667eea","#ff6b6b","#48dbfb"],
                     hole=0.4)
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Age Distribution</div>', unsafe_allow_html=True)
        age_df = df.drop_duplicates("customer_id")
        fig = px.histogram(age_df, x="age", nbins=20,
                           color_discrete_sequence=["#667eea"])
        fig.update_layout(height=300, xaxis_title="Age", yaxis_title="Count")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-header">Top 10 Customers by Revenue</div>', unsafe_allow_html=True)
    top_cust = (df.groupby(["customer_id","customer_name"])["amount"]
                .sum().reset_index().sort_values("amount", ascending=False).head(10))
    fig = px.bar(top_cust, x="customer_name", y="amount",
                 color="amount", color_continuous_scale="Purpor",
                 labels={"amount":"Total Revenue (₹)", "customer_name":"Customer"})
    fig.update_layout(height=360, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-header">State-wise Customer Count</div>', unsafe_allow_html=True)
    state_cust = df.drop_duplicates("customer_id")["state"].value_counts().reset_index()
    state_cust.columns = ["state","customers"]
    fig = px.bar(state_cust.head(12), x="state", y="customers",
                 color="customers", color_continuous_scale="Blues")
    fig.update_layout(height=350, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

# ─── TAB 3: Product Analysis ─────────────────────────────────────────────────
with tab3:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="section-header">Revenue by Category</div>', unsafe_allow_html=True)
        cat_rev = df.groupby("category")["amount"].sum().reset_index().sort_values("amount", ascending=False)
        fig = px.bar(cat_rev, x="amount", y="category", orientation="h",
                     color="amount", color_continuous_scale="Teal",
                     labels={"amount":"Revenue (₹)"})
        fig.update_layout(height=380, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Units Sold by Sub-Category</div>', unsafe_allow_html=True)
        subcat = df.groupby("sub_category")["quantity"].sum().reset_index().sort_values("quantity", ascending=False).head(15)
        fig = px.bar(subcat, x="quantity", y="sub_category", orientation="h",
                     color="quantity", color_continuous_scale="Oranges")
        fig.update_layout(height=380, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-header">Top 15 Products by Revenue</div>', unsafe_allow_html=True)
    top_prod = (df.groupby("product_name")["amount"]
                .sum().reset_index().sort_values("amount", ascending=False).head(15))
    fig = px.bar(top_prod, x="product_name", y="amount",
                 color="amount", color_continuous_scale="Purpor",
                 labels={"amount":"Revenue (₹)", "product_name":"Product"})
    fig.update_layout(height=400, xaxis_tickangle=-35, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-header">Price Distribution by Category</div>', unsafe_allow_html=True)
    price_cat = df.drop_duplicates("product_id")[["category","price"]]
    fig = px.box(price_cat, x="category", y="price", color="category",
                 color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(height=380, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

# ─── TAB 4: Delivery Performance ─────────────────────────────────────────────
with tab4:
    c1, c2, c3 = st.columns(3)
    on_time = df[df["delivery_status"]=="Delivered"]["delivery_time_mins"]
    c1.metric("✅ On-Time Deliveries",  f"{(df['delivery_status']=='Delivered').sum():,}")
    c2.metric("⏱️ Avg Delivery Time",   f"{df['delivery_time_mins'].mean():.1f} min")
    c3.metric("📍 Avg Distance",        f"{df['distance_km'].mean():.2f} km")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="section-header">Delivery Status Split</div>', unsafe_allow_html=True)
        del_status = df["delivery_status"].value_counts().reset_index()
        del_status.columns = ["status","count"]
        fig = px.pie(del_status, values="count", names="status",
                     color_discrete_sequence=["#2ecc71","#e74c3c","#f39c12"],
                     hole=0.4)
        fig.update_layout(height=320)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Delivery Time Distribution</div>', unsafe_allow_html=True)
        fig = px.histogram(df.drop_duplicates("delivery_id"), x="delivery_time_mins",
                           nbins=30, color_discrete_sequence=["#667eea"])
        fig.update_layout(height=320, xaxis_title="Delivery Time (mins)")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-header">Avg Delivery Time by City</div>', unsafe_allow_html=True)
    city_del = (df.groupby("city")["delivery_time_mins"]
                .mean().reset_index().sort_values("delivery_time_mins", ascending=False))
    fig = px.bar(city_del, x="city", y="delivery_time_mins",
                 color="delivery_time_mins", color_continuous_scale="RdYlGn_r",
                 labels={"delivery_time_mins":"Avg Time (min)"})
    fig.update_layout(height=360, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-header">Distance vs Delivery Time</div>', unsafe_allow_html=True)
    scatter_df = df.drop_duplicates("delivery_id").sample(min(3000, len(df)))
    fig = px.scatter(scatter_df, x="distance_km", y="delivery_time_mins",
                     color="delivery_status", opacity=0.5, trendline="ols",
                     labels={"distance_km":"Distance (km)", "delivery_time_mins":"Time (min)"},
                     color_discrete_sequence=["#2ecc71","#e74c3c","#f39c12"])
    fig.update_layout(height=380)
    st.plotly_chart(fig, use_container_width=True)

# ─── TAB 5: Ratings & Reviews ─────────────────────────────────────────────────
with tab5:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="section-header">Rating Distribution</div>', unsafe_allow_html=True)
        rat_dist = df["rating"].value_counts().sort_index().reset_index()
        rat_dist.columns = ["rating","count"]
        fig = px.bar(rat_dist, x="rating", y="count",
                     color="rating", color_continuous_scale="RdYlGn",
                     labels={"count":"# Orders", "rating":"Star Rating"})
        fig.update_layout(height=320, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Avg Rating by Category</div>', unsafe_allow_html=True)
        cat_rat = df.groupby("category")["rating"].mean().reset_index().sort_values("rating", ascending=False)
        fig = px.bar(cat_rat, x="rating", y="category", orientation="h",
                     color="rating", color_continuous_scale="RdYlGn",
                     labels={"rating":"Avg Rating"})
        fig.update_layout(height=320, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-header">Avg Rating by City</div>', unsafe_allow_html=True)
    city_rat = df.groupby("city")["rating"].mean().reset_index().sort_values("rating", ascending=False)
    fig = px.bar(city_rat, x="city", y="rating",
                 color="rating", color_continuous_scale="RdYlGn",
                 labels={"rating":"Avg Rating"})
    fig.update_layout(height=360, coloraxis_showscale=False,
                      yaxis_range=[3.5, 5.0])
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-header">Rating vs Delivery Time</div>', unsafe_allow_html=True)
    rat_del = df.groupby("rating")["delivery_time_mins"].mean().reset_index()
    fig = px.line(rat_del, x="rating", y="delivery_time_mins",
                  markers=True, line_shape="spline",
                  labels={"delivery_time_mins":"Avg Delivery Time (min)", "rating":"Star Rating"},
                  color_discrete_sequence=["#667eea"])
    fig.update_traces(line_width=2.5, marker_size=9)
    fig.update_layout(height=340)
    st.plotly_chart(fig, use_container_width=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.caption("📊 Built by Kanhu Charan Das | Zepto Quick-Commerce Analytics | Data: Zepto_Dataset.xlsx")
