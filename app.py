import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Airbnb Analytics | Interactive Report",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Professional styling ----------
st.markdown("""
<style>
    .stApp {background: linear-gradient(180deg, #f7f9fc 0%, #eef3f8 100%);}
    [data-testid="stSidebar"] {background: #132238;}
    [data-testid="stSidebar"] * {color: #f4f7fb !important;}
    .hero {
        padding: 28px 30px; border-radius: 18px; color: white;
        background: linear-gradient(115deg, #14283f 0%, #245b70 55%, #d66b55 100%);
        margin-bottom: 22px;
    }
    .hero h1 {font-size: 2.2rem; margin: 0 0 6px 0;}
    .hero p {margin: 0; opacity: .9; font-size: 1rem;}
    div[data-testid="stMetric"] {
        background: white; padding: 16px 18px; border-radius: 14px;
        border: 1px solid #e4eaf1; box-shadow: 0 3px 12px rgba(20,40,63,.05);
    }
    .section-note {color:#627286; margin-top:-8px; margin-bottom:14px;}
    .stTabs [data-baseweb="tab"] {font-weight:600;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🏡 Airbnb Data Analytics</h1>
  <p>Explore listing distribution, pricing, availability, host performance and guest reviews — interactively.</p>
</div>
""", unsafe_allow_html=True)

# ---------- Upload ----------
with st.sidebar:
    st.markdown("## 📂 Data source")
    uploaded_file = st.file_uploader(
        "Upload Airbnb CSV dataset",
        type=["csv"],
        help="Upload Airbnb_Open_Data.csv. The dataset stays in this app session."
    )
    st.caption("Your CSV is processed in memory; it is not committed to GitHub.")
    st.markdown("---")
    st.markdown("### 🎛️ Filters")

if uploaded_file is None:
    st.info("👈 Upload **Airbnb_Open_Data.csv** from the sidebar to launch the interactive report.")
    st.markdown("""
    **GitHub setup:** upload `app.py`, `requirements.txt` and `README.md` to your repository.
    Keep the large CSV out of GitHub — upload it here whenever you run the app.
    """)
    st.stop()

try:
    df = pd.read_csv(uploaded_file)
except Exception as exc:
    st.error(f"Could not read this CSV file: {exc}")
    st.stop()

# ---------- Original project: data cleaning ----------
# The cleaning sequence and transformations follow the uploaded notebook.
# The CSV read is supplied by Streamlit's uploader instead of a local relative path.

if "id" in df.columns and "ID" not in df.columns:
    df = df.rename(columns={"id": "ID"})
if "ID" in df.columns:
    df = df.drop_duplicates(subset="ID", keep="first")

rename_map = {
    "NAME": "Name",
    "host id": "Host_id",
    "host_identity_verified": "Host_Identity_Verified",
    "host name": "Host_Name",
    "neighbourhood group": "Neighbourhood_group",
    "country code": "Country_code",
    "room type": "Room_type",
    "Construction year": "Construction_year",
    "service fee": "Service_fee",
    "minimum nights": "Minimum_nights",
    "number of reviews": "No_of_reviews",
    "last review": "Last_review",
    "review rate number": "Ratings",
    "calculated host listings count": "calculated_host_listings_count",
    "availability 365": "availability_365"
}
df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})

if "Host_id" in df.columns:
    duplicate_rows2 = df[df.duplicated(subset=["Host_id"], keep=False)]
if "Host_Identity_Verified" in df.columns:
    df["Host_Identity_Verified"] = df["Host_Identity_Verified"].fillna("unconfirmed")
if "Host_Name" in df.columns:
    df["Host_Name"] = df["Host_Name"].fillna("Unknown Host")
    df["Host_Name"] = df["Host_Name"].astype(str).str.strip().str.title()
if "Neighbourhood_group" in df.columns:
    df["Neighbourhood_group"] = df["Neighbourhood_group"].replace(
        {"brookln": "Brooklyn", "manhatan": "Manhattan"}
    )
    df = df.dropna(subset=["Neighbourhood_group"])
if "neighbourhood" in df.columns:
    df["neighbourhood"] = df["neighbourhood"].fillna("Unknown")
if "Country_code" in df.columns:
    df["Country_code"] = df["Country_code"].fillna("US")
if "instant_bookable" in df.columns:
    df["instant_bookable"] = df["instant_bookable"].astype(bool)
if "cancellation_policy" in df.columns:
    df["cancellation_policy"] = df["cancellation_policy"].fillna("Not_Mentioned")
if "Construction_year" in df.columns:
    df["Construction_year"] = df["Construction_year"].fillna(2014).astype("int64")
if "price" in df.columns:
    df = df.dropna(subset=["price"])
    df["price"] = df["price"].astype(str).str.replace(r"[\$,]", "", regex=True).str.strip()
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df = df.dropna(subset=["price"])
    df["price"] = df["price"].astype("int64")
if "Service_fee" in df.columns:
    df["Service_fee"] = df["Service_fee"].astype(str).str.replace(r"[\$,]", "", regex=True).str.strip()
    df["Service_fee"] = pd.to_numeric(df["Service_fee"], errors="coerce")
    if "price" in df.columns:
        df["Service_fee"] = df["Service_fee"].fillna(df["price"] * 0.20)
    df["Service_fee"] = df["Service_fee"].fillna(0).astype("int64")
if "Minimum_nights" in df.columns:
    df["Minimum_nights"] = pd.to_numeric(df["Minimum_nights"], errors="coerce")
    df["Minimum_nights"] = df["Minimum_nights"].fillna(1)
    df["Minimum_nights"] = df["Minimum_nights"].astype(str).str.replace(r"[-]", "", regex=True).str.strip()
    df["Minimum_nights"] = pd.to_numeric(df["Minimum_nights"], errors="coerce").fillna(1).astype("int64")
if "No_of_reviews" in df.columns:
    df["No_of_reviews"] = pd.to_numeric(df["No_of_reviews"], errors="coerce")
if "Last_review" in df.columns:
    # errors="coerce" is used here so missing/invalid review dates remain NaT.
    df["Last_review"] = pd.to_datetime(df["Last_review"], errors="coerce")
if "reviews per month" in df.columns:
    df = df.drop(columns=["reviews per month"])
if "Ratings" in df.columns:
    df["Ratings"] = pd.to_numeric(df["Ratings"], errors="coerce").astype("Int64")
if "Host_Name" in df.columns and "calculated_host_listings_count" in df.columns:
    host_listings_count = df["Host_Name"].value_counts()
    df.loc[df["calculated_host_listings_count"].isna(), "calculated_host_listings_count"] = (
        df["Host_Name"].map(host_listings_count)
    )
    df["calculated_host_listings_count"] = pd.to_numeric(
        df["calculated_host_listings_count"], errors="coerce"
    ).fillna(0).astype("int64")

# Numeric safety for charts; original columns and analysis intent are retained.
for col in ["price", "Service_fee", "Minimum_nights", "No_of_reviews",
            "Ratings", "availability_365", "calculated_host_listings_count",
            "Construction_year"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

if "Last_review" in df.columns:
    df["last_review_month"] = df["Last_review"].dt.month
    df["last_review_year"] = df["Last_review"].dt.year
if "availability_365" in df.columns:
    def availability_category(days):
        if pd.isna(days):
            return "Unknown"
        if days <= 60:
            return "Low Availability (0–60 days)"
        elif days <= 180:
            return "Moderate Availability (61–180 days)"
        elif days <= 300:
            return "High Availability (181–300 days)"
        else:
            return "Very High Availability (301–365 days)"
    df["availability_category"] = df["availability_365"].apply(availability_category)

# ---------- Sidebar filters ----------
city_col = "Neighbourhood_group" if "Neighbourhood_group" in df.columns else None
room_col = "Room_type" if "Room_type" in df.columns else None
filtered = df.copy()

with st.sidebar:
    if city_col:
        cities = sorted(df[city_col].dropna().astype(str).unique().tolist())
        selected_cities = st.multiselect("Neighbourhood group", cities, default=cities)
        filtered = filtered[filtered[city_col].astype(str).isin(selected_cities)]
    if room_col:
        rooms = sorted(df[room_col].dropna().astype(str).unique().tolist())
        selected_rooms = st.multiselect("Room type", rooms, default=rooms)
        filtered = filtered[filtered[room_col].astype(str).isin(selected_rooms)]
    if "price" in df.columns and df["price"].notna().any():
        min_p, max_p = int(df["price"].min()), int(df["price"].max())
        if min_p < max_p:
            price_range = st.slider("Price range", min_p, max_p, (min_p, max_p))
            filtered = filtered[filtered["price"].between(*price_range)]

if filtered.empty:
    st.warning("No listings match the selected filters. Change the filters in the sidebar.")
    st.stop()

# ---------- KPI row ----------
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total listings", f"{len(filtered):,}")
if "Host_Name" in filtered:
    k2.metric("Unique hosts", f"{filtered['Host_Name'].nunique():,}")
if "price" in filtered:
    k3.metric("Average price", f"${filtered['price'].mean():,.0f}")
if "Ratings" in filtered:
    k4.metric("Average rating", f"{filtered['Ratings'].mean():.2f}" if filtered["Ratings"].notna().any() else "N/A")
if "No_of_reviews" in filtered:
    k5.metric("Total reviews", f"{filtered['No_of_reviews'].sum():,.0f}")

tabs = st.tabs(["✨ Overview", "📍 Listings", "💰 Pricing", "📅 Availability", "🧑‍💼 Hosts", "⭐ Reviews", "🧾 Data explorer"])

def show_chart(fig, key):
    fig.update_layout(
        template="plotly_white", height=440,
        margin=dict(l=20, r=20, t=65, b=35),
        title_font=dict(size=18, color="#20354d"),
        font=dict(family="Arial", color="#33465c"),
        hoverlabel=dict(bgcolor="white")
    )
    st.plotly_chart(fig, use_container_width=True, key=key,
                    config={"displayModeBar": True, "scrollZoom": True})

with tabs[0]:
    st.subheader("Market snapshot")
    st.markdown('<p class="section-note">Use the sidebar filters to explore a selected slice of the Airbnb market.</p>', unsafe_allow_html=True)
    left, right = st.columns(2)
    if city_col:
        counts = filtered[city_col].value_counts().rename_axis("Neighbourhood group").reset_index(name="Listings")
        with left:
            show_chart(px.bar(counts, x="Neighbourhood group", y="Listings",
                              color="Listings", color_continuous_scale="Tealgrn",
                              title="Listings by neighbourhood group"), "overview_city")
    if room_col:
        room_counts = filtered[room_col].value_counts().rename_axis("Room type").reset_index(name="Listings")
        with right:
            show_chart(px.pie(room_counts, names="Room type", values="Listings",
                              hole=.58, title="Room type mix"), "overview_rooms")
    if "price" in filtered and "Ratings" in filtered:
        show_chart(px.scatter(filtered.dropna(subset=["price", "Ratings"]),
                              x="price", y="Ratings", color=room_col if room_col else None,
                              hover_name="Name" if "Name" in filtered else None,
                              title="Price vs rating", opacity=.55),
                   "overview_scatter")

with tabs[1]:
    st.subheader("Listing distribution")
    left, right = st.columns(2)
    if "neighbourhood" in filtered:
        top_neighbourhoods = filtered["neighbourhood"].value_counts().head(10).sort_values().reset_index()
        top_neighbourhoods.columns = ["Neighbourhood", "Listings"]
        with left:
            show_chart(px.bar(top_neighbourhoods, x="Listings", y="Neighbourhood",
                              orientation="h", color="Listings", color_continuous_scale="Teal",
                              title="Top 10 neighbourhoods by listings"), "top_neighbourhoods")
    if city_col and room_col:
        cross = pd.crosstab(filtered[city_col], filtered[room_col]).reset_index().melt(
            id_vars=city_col, var_name="Room type", value_name="Listings")
        with right:
            show_chart(px.bar(cross, x=city_col, y="Listings", color="Room type",
                              barmode="group", title="Room types across neighbourhood groups"),
                       "room_by_city")
    if "Name" in filtered and "availability_365" in filtered:
        most_available = filtered.nlargest(10, "availability_365")[["Name", "availability_365"]]
        show_chart(px.bar(most_available.sort_values("availability_365"),
                          x="availability_365", y="Name", orientation="h",
                          title="10 most available listings", color="availability_365",
                          color_continuous_scale="Teal"), "most_available")

with tabs[2]:
    st.subheader("Pricing analysis")
    if "price" in filtered:
        left, right = st.columns(2)
        if "neighbourhood" in filtered:
            avg_price = filtered.groupby("neighbourhood", dropna=True)["price"].mean().nlargest(10).sort_values().reset_index()
            with left:
                show_chart(px.bar(avg_price, x="price", y="neighbourhood", orientation="h",
                                  title="Top 10 neighbourhoods by average price",
                                  color="price", color_continuous_scale="Sunset"), "avg_price")
            low_price = filtered.groupby("neighbourhood", dropna=True)["price"].mean().nsmallest(10).reset_index()
            with right:
                show_chart(px.bar(low_price, x="neighbourhood", y="price",
                                  title="10 lowest average-price neighbourhoods",
                                  color="price", color_continuous_scale="Teal"), "low_price")
        show_chart(px.histogram(filtered, x="price", nbins=50, marginal="box",
                                title="Listing price distribution", color_discrete_sequence=["#287c82"]),
                   "price_hist")
        if room_col:
            room_price = filtered.groupby(room_col)["price"].agg(["mean", "median", "count"]).reset_index()
            show_chart(px.bar(room_price, x=room_col, y="mean", color="count",
                              title="Average price by room type", labels={"mean":"Average price"}),
                       "room_price")

with tabs[3]:
    st.subheader("Availability trends")
    if "availability_365" in filtered:
        left, right = st.columns(2)
        avail = filtered["availability_category"].value_counts().rename_axis("Availability category").reset_index(name="Listings")
        with left:
            show_chart(px.bar(avail, x="Availability category", y="Listings", color="Availability category",
                              title="Listings by availability category"), "availability_category")
        if "last_review_year" in filtered:
            yearly = filtered.dropna(subset=["last_review_year"]).groupby(
                ["last_review_year", "availability_category"]).size().reset_index(name="Listing Count")
            with right:
                show_chart(px.line(yearly, x="last_review_year", y="Listing Count",
                                   color="availability_category", markers=True,
                                   title="Availability categories by last-review year"),
                           "availability_year")
        if "last_review_month" in filtered:
            monthly = filtered.dropna(subset=["last_review_month"]).groupby(
                ["last_review_month", "availability_category"]).size().reset_index(name="Listing Count")
            show_chart(px.line(monthly, x="last_review_month", y="Listing Count",
                               color="availability_category", markers=True,
                               title="Monthly pattern by last-review month"),
                       "availability_month")

with tabs[4]:
    st.subheader("Host analysis")
    if "Host_Name" in filtered:
        host_count = filtered.groupby("Host_Name").size().sort_values(ascending=False).head(10).sort_values().reset_index(name="Listings")
        show_chart(px.bar(host_count, x="Listings", y="Host_Name", orientation="h",
                          title="Top 10 hosts by listings", color="Listings",
                          color_continuous_scale="Teal"), "top_hosts")
        if "Host_Identity_Verified" in filtered and "price" in filtered:
            verified = filtered.groupby("Host_Identity_Verified")["price"].mean().reset_index()
            show_chart(px.bar(verified, x="Host_Identity_Verified", y="price",
                              title="Average listing price by host verification status",
                              color="Host_Identity_Verified"), "verified_price")
        if "calculated_host_listings_count" in filtered and "Ratings" in filtered:
            host_metrics = filtered.groupby("Host_Name")[["calculated_host_listings_count", "Ratings"]].mean().reset_index()
            show_chart(px.scatter(host_metrics, x="calculated_host_listings_count", y="Ratings",
                                  hover_name="Host_Name", title="Host portfolio size vs average rating"),
                       "host_scatter")

with tabs[5]:
    st.subheader("Reviews & ratings")
    left, right = st.columns(2)
    if "neighbourhood" in filtered and "Ratings" in filtered:
        rating_area = filtered.groupby("neighbourhood")["Ratings"].mean().nlargest(15).sort_values().reset_index()
        with left:
            show_chart(px.bar(rating_area, x="Ratings", y="neighbourhood", orientation="h",
                              title="Top neighbourhoods by average rating"), "rating_area")
    if "neighbourhood" in filtered and "No_of_reviews" in filtered:
        review_area = filtered.groupby("neighbourhood")["No_of_reviews"].sum().nlargest(15).sort_values().reset_index()
        with right:
            show_chart(px.bar(review_area, x="No_of_reviews", y="neighbourhood", orientation="h",
                              title="Top neighbourhoods by total reviews"), "review_area")
    corr_cols = [c for c in ["No_of_reviews", "Ratings", "Minimum_nights", "availability_365", "price"] if c in filtered]
    if len(corr_cols) >= 2:
        corr = filtered[corr_cols].corr(numeric_only=True)
        show_chart(px.imshow(corr, text_auto=".2f", aspect="auto",
                             color_continuous_scale="RdBu", zmin=-1, zmax=1,
                             title="Correlation between engagement and listing features"),
                   "correlation")

with tabs[6]:
    st.subheader("Cleaned dataset explorer")
    st.caption(f"{len(filtered):,} rows after current filters · {filtered.shape[1]} columns")
    st.dataframe(filtered, use_container_width=True, height=480)
    csv_bytes = filtered.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download filtered & cleaned CSV",
                       data=csv_bytes, file_name="airbnb_cleaned_filtered.csv",
                       mime="text/csv", use_container_width=True)
    with st.expander("Data quality summary"):
        quality = pd.DataFrame({
            "Column": filtered.columns,
            "Data type": [str(t) for t in filtered.dtypes],
            "Missing values": [int(filtered[c].isna().sum()) for c in filtered.columns],
            "Missing %": [round(filtered[c].isna().mean()*100, 2) for c in filtered.columns]
        })
        st.dataframe(quality, use_container_width=True)

st.markdown("---")
st.caption("Airbnb Analytics · Built with Streamlit + Plotly · Hover, zoom, pan and download chart data from the chart toolbar.")
