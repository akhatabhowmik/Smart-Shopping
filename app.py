import streamlit as st
import pandas as pd
import json
import os

# ── Page Config ────────────────────────────────────────────
st.set_page_config(
    page_title="ShopSmart — AI Recommendations",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.main { background-color: #0f0f13; }

.hero-banner {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    border-radius: 16px; padding: 40px; margin-bottom: 32px;
    border: 1px solid rgba(255,255,255,0.08);
}
.hero-title {
    font-size: 2.8rem; font-weight: 700; color: #ffffff;
    background: linear-gradient(135deg, #e879f9, #818cf8, #38bdf8);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin-bottom: 8px;
}
.hero-sub { color: #94a3b8; font-size: 1.05rem; }

.product-card {
    background: linear-gradient(145deg, #1e1e2e, #252538);
    border-radius: 12px; padding: 0;
    border: 1px solid rgba(255,255,255,0.06);
    box-shadow: 0 4px 16px rgba(0,0,0,0.4);
    transition: transform 0.2s, border-color 0.2s;
    overflow: hidden; margin-bottom: 16px;
}
.product-card:hover { transform: translateY(-4px); border-color: rgba(129,140,248,0.4); }

.product-info { padding: 12px 14px 14px; }
.product-name { font-size: 0.95rem; font-weight: 600; color: #f1f5f9; margin-bottom: 4px; }
.product-cat  { font-size: 0.75rem; color: #94a3b8; margin-bottom: 8px; }

.badge {
    display: inline-block; font-size: 0.68rem; font-weight: 600;
    padding: 2px 8px; border-radius: 20px; margin-right: 4px;
}
.badge-clothing    { background: #1e3a5f; color: #60a5fa; }
.badge-footwear    { background: #3b1f1f; color: #f87171; }
.badge-outerwear   { background: #1b2e1f; color: #4ade80; }
.badge-accessories { background: #2e1b3b; color: #c084fc; }

.section-title {
    font-size: 1.3rem; font-weight: 700; color: #f1f5f9;
    border-left: 4px solid #818cf8; padding-left: 12px; margin: 24px 0 16px;
}
.rec-header {
    background: linear-gradient(135deg, #1a1a2e, #1e1e3e);
    border-radius: 12px; padding: 16px 20px; margin-bottom: 20px;
    border: 1px solid rgba(129,140,248,0.2);
}
.rec-viewing { color: #94a3b8; font-size: 0.85rem; margin-bottom: 4px; }
.rec-name    { color: #c084fc; font-size: 1.1rem; font-weight: 600; }

.sidebar-filter { color: #e2e8f0; font-weight: 500; font-size: 0.9rem; }
.stSelectbox > div, .stTextInput > div { background: #1e1e2e !important; }
</style>
""", unsafe_allow_html=True)

# ── Data Loading ────────────────────────────────────────────
@st.cache_data
def load_data():
    catalog = pd.read_csv("app_product_catalog.csv")
    with open("product_recommendations.json") as f:
        recs = json.load(f)
    return catalog, recs

catalog, recommendations = load_data()

# ── Image Helper ────────────────────────────────────────────
CATEGORY_IMAGES = {
    "Clothing":    "images/clothing_placeholder.jpg",
    "Footwear":    "images/footwear_placeholder.jpg",
    "Outerwear":   "images/outerwear_placeholder.jpg",
    "Accessories": "images/accessories_placeholder.jpg",
}
BADGE_CLASS = {
    "Clothing": "badge-clothing", "Footwear": "badge-footwear",
    "Outerwear": "badge-outerwear", "Accessories": "badge-accessories",
}

def get_image(category):
    path = CATEGORY_IMAGES.get(category, "images/clothing_placeholder.jpg")
    return path if os.path.exists(path) else None

# ── Session State ────────────────────────────────────────────
if "selected_product" not in st.session_state:
    st.session_state.selected_product = None

# ── Sidebar ─────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🛍️ ShopSmart")
    st.markdown("*AI-Powered Recommendations*")
    st.divider()

    st.markdown('<p class="sidebar-filter">Search Products</p>', unsafe_allow_html=True)
    search_query = st.text_input("", placeholder="e.g. Coat, Sneakers, Scarf...", label_visibility="collapsed")

    st.markdown('<p class="sidebar-filter">Filter by Category</p>', unsafe_allow_html=True)
    categories = ["All"] + sorted(catalog["category"].unique().tolist())
    selected_category = st.selectbox("", categories, label_visibility="collapsed")

    st.markdown('<p class="sidebar-filter">Filter by Size</p>', unsafe_allow_html=True)
    sizes = ["All"] + sorted(catalog["size"].dropna().unique().tolist())
    selected_size = st.selectbox("", sizes, label_visibility="collapsed", key="size")

    st.divider()
    st.markdown(f"**{len(catalog):,}** products in catalog")
    if st.session_state.selected_product:
        if st.button("← Back to Browse", use_container_width=True):
            st.session_state.selected_product = None
            st.rerun()

# ── Hero Banner ─────────────────────────────────────────────
st.markdown("""
<div class="hero-banner">
    <div class="hero-title">ShopSmart 🛍️</div>
    <div class="hero-sub">Browse our catalog and discover AI-powered "You Might Also Like" recommendations.</div>
</div>
""", unsafe_allow_html=True)

# ── Filter Catalog ───────────────────────────────────────────
filtered = catalog.copy()
if search_query:
    filtered = filtered[filtered["item_purchased"].str.contains(search_query, case=False, na=False)]
if selected_category != "All":
    filtered = filtered[filtered["category"] == selected_category]
if selected_size != "All":
    filtered = filtered[filtered["size"] == selected_size]
filtered = filtered.drop_duplicates(subset=["product_id"])

# ── Product Card Helper ──────────────────────────────────────
def render_product_card(row, col, is_rec=False):
    with col:
        img = get_image(row["category"])
        if img:
            st.image(img, use_container_width=True)
        badge = BADGE_CLASS.get(row["category"], "badge-clothing")
        st.markdown(f"""
        <div class="product-info">
            <div class="product-name">{row['color']} {row['size']} {row['item_purchased']}</div>
            <div class="product-cat">{row['category']}</div>
            <span class="badge {badge}">{row['category']}</span>
        </div>
        """, unsafe_allow_html=True)

        btn_label = "View Recommendations" if not is_rec else "Select"
        if st.button(btn_label, key=f"btn_{row['product_id']}_{is_rec}", use_container_width=True):
            st.session_state.selected_product = row["product_id"]
            st.rerun()

# ── Main View ────────────────────────────────────────────────
if st.session_state.selected_product:
    # ── Product Detail + Recommendations ────────────────────
    product_id = st.session_state.selected_product
    product_row = catalog[catalog["product_id"] == product_id].iloc[0]

    st.markdown(f"""
    <div class="rec-header">
        <div class="rec-viewing">Currently Viewing</div>
        <div class="rec-name">{product_row['color']} {product_row['size']} {product_row['item_purchased']} — {product_row['category']}</div>
    </div>
    """, unsafe_allow_html=True)

    col_img, col_info = st.columns([1, 2])
    with col_img:
        img = get_image(product_row["category"])
        if img:
            st.image(img, use_container_width=True)
    with col_info:
        st.markdown(f"### {product_row['color']} {product_row['size']} {product_row['item_purchased']}")
        badge = BADGE_CLASS.get(product_row["category"], "badge-clothing")
        st.markdown(f'<span class="badge {badge}">{product_row["category"]}</span>', unsafe_allow_html=True)
        st.markdown(f"**Size:** `{product_row['size']}`  **Color:** `{product_row['color']}`")
        st.markdown(f"**Product ID:** `{product_id}`")

    st.markdown('<div class="section-title">✨ You Might Also Like</div>', unsafe_allow_html=True)
    rec_ids = recommendations.get(product_id, [])
    rec_products = catalog[catalog["product_id"].isin(rec_ids)].drop_duplicates(subset=["product_id"])

    if rec_products.empty:
        st.info("No recommendations found for this product.")
    else:
        rec_cols = st.columns(5)
        for idx, (_, row) in enumerate(rec_products.head(10).iterrows()):
            render_product_card(row, rec_cols[idx % 5], is_rec=True)

else:
    # ── Browse Catalog ───────────────────────────────────────
    st.markdown(f'<div class="section-title">Browse Products ({len(filtered)} results)</div>', unsafe_allow_html=True)

    if filtered.empty:
        st.warning("No products match your search. Try adjusting your filters.")
    else:
        COLS = 4
        cols = st.columns(COLS)
        for idx, (_, row) in enumerate(filtered.head(40).iterrows()):
            render_product_card(row, cols[idx % COLS])
