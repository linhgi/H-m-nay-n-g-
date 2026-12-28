import random
import re
import urllib.parse
import streamlit as st

try:
    from streamlit_js_eval import get_geolocation
except ImportError:
    get_geolocation = None

# ==========================================
# CẤU HÌNH TRANG
# ==========================================
st.set_page_config(
    page_title="Hôm nay ăn gì?",
    page_icon="🍪",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Khởi tạo session state
if "current_dish" not in st.session_state:
    st.session_state["current_dish"] = None
if "selected_group" not in st.session_state:
    st.session_state["selected_group"] = "Tất cả"
if "saved_dishes" not in st.session_state:
    st.session_state["saved_dishes"] = []
if "show_recipe" not in st.session_state:
    st.session_state["show_recipe"] = False
if "show_menu" not in st.session_state:
    st.session_state["show_menu"] = False

# ==========================================
# CSS GIAO DIỆN KEM CHẤM BI & NÂU ẤM
# ==========================================
st.markdown(
    """
    <link href="https://fonts.googleapis.com/css2?family=Dancing+Script:wght@700&family=Quicksand:wght@500;600;700&display=swap" rel="stylesheet">
    <style>
    :root {
        --bg-cream: #FBF4E9;
        --bg-card: #FFFDF9;
        --bg-soft: #F7EFE4;
        --brown: #9E7B56;
        --brown-dark: #7D5E3E;
        --ink: #3B2F2F;
        --ink-muted: #7A695A;
        --border: #E8DBC8;
    }

    html, body, .stApp, [data-testid="stAppViewContainer"] {
        background-color: var(--bg-cream) !important;
        background-image: radial-gradient(#E8D8C3 1.4px, transparent 1.4px) !important;
        background-size: 22px 22px !important;
        color: var(--ink) !important;
        font-family: 'Quicksand', -apple-system, BlinkMacSystemFont, sans-serif !important;
        -webkit-font-smoothing: antialiased;
    }

    /* Khóa chữ đậm rõ nét chống Dark Mode điện thoại */
    .stApp p, .stApp span, .stApp label, .stApp li,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stMarkdownContainer"] p {
        color: var(--ink) !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] {
        background-color: var(--bg-soft) !important;
        border-right: 1px solid var(--border);
    }

    .block-container {
        max-width: 920px !important;
        padding-top: 1.4rem !important;
        padding-bottom: 2.5rem !important;
    }

    /* Viền ren lượn sóng trên & dưới banner */
    .lace-top, .lace-bottom {
        height: 16px;
        width: 100%;
        background-repeat: repeat-x;
        background-size: 28px 16px;
    }
    .lace-top {
        background-image: radial-gradient(circle at 14px 16px, transparent 10px, #FFFFFF 10.5px);
        border-top-left-radius: 18px;
        border-top-right-radius: 18px;
        margin-bottom: -1px;
    }
    .lace-bottom {
        background-image: radial-gradient(circle at 14px 0px, transparent 10px, #FFFFFF 10.5px);
        border-bottom-left-radius: 18px;
        border-bottom-right-radius: 18px;
        margin-top: -1px;
    }

    /* Banner chính */
    .hero-banner {
        background:
            linear-gradient(120deg, rgba(46, 31, 20, 0.78) 0%, rgba(79, 55, 36, 0.58) 55%, rgba(46, 31, 20, 0.72) 100%),
            radial-gradient(circle at 75% 40%, #D9A679 0%, #8E6240 48%, #4A3222 100%);
        border-radius: 0;
        padding: 46px 38px;
        box-shadow: 0 10px 28px rgba(74, 50, 34, 0.14);
        margin-bottom: 0;
    }
    .hero-banner, .hero-banner * {
        color: #FFFFFF !important;
    }
    .hero-eyebrow {
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 1.8px;
        text-transform: uppercase;
        opacity: 0.92 !important;
        margin-bottom: 6px;
    }
    .hero-title {
        font-family: 'Dancing Script', cursive !important;
        font-size: clamp(2.8rem, 6vw, 4.2rem);
        font-weight: 700;
        line-height: 1.1;
        margin: 0 0 12px 0;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.25);
    }
    .hero-sub {
        font-size: 0.98rem;
        max-width: 440px;
        line-height: 1.55;
        margin: 0;
        opacity: 0.94 !important;
    }

    /* Khung gợi ý món */
    .suggest-box {
        background-color: var(--bg-soft);
        border: 1.5px solid var(--border);
        border-radius: 18px;
        padding: 28px 24px;
        text-align: center;
        margin: 14px 0 16px 0;
    }
    .suggest-label {
        font-size: 0.85rem;
        color: var(--ink-muted) !important;
        font-weight: 600;
        margin-bottom: 6px;
    }
    .suggest-dish {
        font-size: 1.65rem;
        font-weight: 700;
        color: var(--brown-dark) !important;
        margin: 4px 0 8px 0;
    }
    .suggest-empty {
        font-style: italic;
        font-size: 1.05rem;
        color: var(--ink-muted) !important;
        margin: 6px 0;
    }
    .pill-tag {
        display: inline-block;
        background: #FFFFFF;
        border: 1px solid var(--border);
        color: var(--brown-dark) !important;
        border-radius: 999px;
        padding: 3px 12px;
        font-size: 0.8rem;
        font-weight: 600;
        margin: 2px 4px;
    }

    /* Nút bấm dạng viên thuốc */
    .stButton > button {
        background-color: #FFFFFF !important;
        color: var(--ink) !important;
        border: 1.5px solid var(--border) !important;
        border-radius: 999px !important;
        font-weight: 700 !important;
        font-size: 0.88rem !important;
        padding: 0.42rem 0.95rem !important;
        box-shadow: 0 2px 6px rgba(74, 50, 34, 0.05) !important;
        transition: all 0.15s ease;
    }
    .stButton > button:hover {
        border-color: var(--brown) !important;
        background-color: #FBF4E9 !important;
    }
    .stButton > button[kind="primary"],
    .stButton > button[kind="primary"] * {
        background-color: var(--brown) !important;
        border-color: var(--brown) !important;
        color: #FFFFFF !important;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: var(--brown-dark) !important;
        border-color: var(--brown-dark) !important;
    }

    /* Link button đồng bộ */
    [data-testid="stLinkButton"] > a {
        background-color: var(--bg-soft) !important;
        color: var(--brown-dark) !important;
        border: 1.5px solid var(--border) !important;
        border-radius: 999px !important;
        font-weight: 700 !important;
        font-size: 0.86rem !important;
    }
    [data-testid="stLinkButton"] > a:hover {
        background-color: var(--brown) !important;
        color: #FFFFFF !important;
        border-color: var(--brown) !important;
    }

    /* Ô nhập & select */
    [data-baseweb="input"] > div, [data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border-color: var(--border) !important;
        border-radius: 999px !important;
        color: var(--ink) !important;
    }

    /* Expander gọn nhẹ */
    [data-testid="stExpander"] {
        background-color: var(--bg-card) !important;
        border: 1.5px solid var(--border) !important;
        border-radius: 16px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# DỮ LIỆU MÓN ĂN (GỘP BASE + EXTRA)
# ==========================================
BASE_DISHES = [
    {"name": "Mì Cay Hàn Quốc", "group": "Món nước", "price": "40k - 65k", "region": "Quốc tế / Phổ biến", "desc": "Cay nồng nhiều cấp độ, dễ tìm quán quanh bạn hoặc đặt ship nhanh."},
    {"name": "Phở Bò Tái Nạm", "group": "Món nước", "price": "40k - 65k", "region": "Miền Bắc", "desc": "Nước dùng ninh xương đậm đà, bánh phở mềm, thơm mùi quế hồi."},
    {"name": "Bún Chả Hà Nội", "group": "Cuốn & khô", "price": "40k - 65k", "region": "Miền Bắc", "desc": "Chả nướng than hoa thơm lừng ăn kèm bún rối và nước mắm chua ngọt."},
    {"name": "Cơm Tấm Sườn Bì Chả", "group": "Cơm", "price": "35k - 65k", "region": "Miền Nam", "desc": "Sườn cốt lết nướng mật ong, bì, chả trứng và đồ chua."},
    {"name": "Bánh Mì Thập Cẩm", "group": "Cuốn & khô", "price": "20k - 35k", "region": "Phổ biến", "desc": "Vỏ giòn, pate béo, chả lụa, rau thơm và nước sốt đậm đà."},
    {"name": "Mì Quảng Gà", "group": "Món nước", "price": "35k - 60k", "region": "Miền Trung", "desc": "Sợi mì vàng nghệ, nước dùng sền sệt, đậu phộng rang và bánh tráng giòn."},
    {"name": "Cơm Gà Hải Nam", "group": "Cơm", "price": "45k - 75k", "region": "Quốc tế / Phổ biến", "desc": "Cơm nấu nước luộc gà thơm ngậy, thịt gà mềm mọng."},
    {"name": "Lẩu Tokbokki Phô Mai", "group": "Lẩu & nướng", "price": "80k - 150k", "region": "Quốc tế / Phổ biến", "desc": "Cay ngọt vừa miệng, kéo sợi phô mai hấp dẫn cho nhóm bạn."},
]

EXTRA_DISHES = [
    # --- Thanh đạm / Dễ ăn ---
    {"name": "Phở gà ta", "group": "Món nước", "price": "35k - 55k", "region": "Miền Bắc", "desc": "Nước dùng thanh đạm, ít dầu mỡ, mềm dễ ăn"},
    {"name": "Cháo sườn sụn", "group": "Món nước", "price": "25k - 40k", "region": "Miền Bắc", "desc": "Cháo mềm thanh đạm, hợp trẻ em và người lớn tuổi"},
    {"name": "Miến gà nấm hương", "group": "Món nước", "price": "35k - 50k", "region": "Miền Bắc", "desc": "Thanh đạm, nhẹ bụng, không dầu mỡ"},
    {"name": "Súp gà ngô non", "group": "Món nước", "price": "25k - 40k", "region": "Phổ biến", "desc": "Súp ấm nóng, thanh đạm, dễ tiêu hóa"},
    {"name": "Hủ tiếu Nam Vang", "group": "Món nước", "price": "40k - 60k", "region": "Miền Nam", "desc": "Nước dùng ngọt thanh, có thịt băm, tôm và trứng cút"},
    {"name": "Bún mọc dọc mùng", "group": "Món nước", "price": "35k - 50k", "region": "Miền Bắc", "desc": "Vị thanh mát, dễ ăn sáng hoặc trưa"},
    # --- Cay / Đậm đà / Lẩu & nướng ---
    {"name": "Bún bò Huế", "group": "Món nước", "price": "40k - 65k", "region": "Miền Trung", "desc": "Nước dùng đậm đà, sa tế cay nồng, chả cua và thịt bò"},
    {"name": "Lẩu Thái chua cay", "group": "Lẩu & nướng", "price": "150k - 250k", "region": "Quốc tế", "desc": "Vị chua cay đậm đà, hợp ăn nhóm đông"},
    {"name": "Cánh gà sốt cay", "group": "Món mặn", "price": "50k - 80k", "region": "Quốc tế", "desc": "Đậm đà cay ngọt, hợp sinh viên và người trẻ"},
    {"name": "Bún đậu mắm tôm", "group": "Cuốn & khô", "price": "40k - 65k", "region": "Miền Bắc", "desc": "Đậm đà, có đậu rán, chả cốm, thịt luộc"},
    {"name": "Bò nướng lá lốt", "group": "Lẩu & nướng", "price": "55k - 90k", "region": "Miền Nam", "desc": "Thịt bò băm nướng thơm mùi lá lốt, ăn kèm bún và rau sống"},
    # --- Món chay ---
    {"name": "Cơm chay thập cẩm", "group": "Món chay", "price": "30k - 50k", "region": "Phổ biến", "desc": "Đậu hũ sốt cà, nấm kho, rau củ luộc thanh đạm"},
    {"name": "Phở chay nấm", "group": "Món chay", "price": "35k - 50k", "region": "Phổ biến", "desc": "Nước dùng rau củ ngọt thanh, nấm đông cô và đậu hũ"},
    {"name": "Bún riêu chay", "group": "Món chay", "price": "30k - 45k", "region": "Phổ biến", "desc": "Chua thanh dịu nhẹ, đậu hũ chiên và nấm"},
    {"name": "Đậu hũ non sốt nấm", "group": "Món chay", "price": "40k - 65k", "region": "Phổ biến", "desc": "Món chay mềm, thanh đạm, không thịt"},
    {"name": "Gỏi cuốn chay", "group": "Món chay", "price": "25k - 40k", "region": "Miền Nam", "desc": "Rau sống, bún, đậu hũ, nấm, chấm tương"},
    # --- Eat Clean / Giàu đạm ---
    {"name": "Salad ức gà nướng", "group": "Cuốn & khô", "price": "45k - 70k", "region": "Phổ biến", "desc": "Eat clean, giàu đạm, ít tinh bột, rau xanh tươi"},
    {"name": "Gỏi cuốn tôm thịt", "group": "Cuốn & khô", "price": "30k - 50k", "region": "Miền Nam", "desc": "Cuốn thanh đạm, ít dầu mỡ, có tôm và thịt luộc"},
    {"name": "Cá hồi áp chảo măng tây", "group": "Món mặn", "price": "110k - 180k", "region": "Quốc tế", "desc": "Eat clean, giàu đạm, cá tươi không dầu mỡ thừa"},
    {"name": "Bún gạo lứt ức gà", "group": "Cuốn & khô", "price": "45k - 65k", "region": "Phổ biến", "desc": "Healthy, ít calo, giàu đạm cho người ăn kiêng"},
    {"name": "Nộm gà xé phay", "group": "Cuốn & khô", "price": "35k - 55k", "region": "Miền Bắc", "desc": "Chua ngọt nhẹ, thanh đạm, ít tinh bột"},
    {"name": "Cơm ức gà luộc", "group": "Cơm", "price": "40k - 55k", "region": "Phổ biến", "desc": "Giàu đạm, ít béo, hợp người tập gym"},
    {"name": "Bò bít tết sốt tiêu đen", "group": "Món mặn", "price": "90k - 150k", "region": "Quốc tế", "desc": "Giàu đạm từ thịt bò, ăn kèm khoai và salad"},
    {"name": "Cơm gà nướng mật ong", "group": "Cơm", "price": "40k - 60k", "region": "Phổ biến", "desc": "Giàu đạm, vị ngọt mặn đậm đà"},
    {"name": "Trứng cuộn thịt băm", "group": "Món mặn", "price": "30k - 45k", "region": "Phổ biến", "desc": "Giàu đạm, dễ ăn, hợp bữa sáng hoặc trưa"},
    # --- Tráng miệng / Ăn vặt ---
    {"name": "Gà rán giòn", "group": "Món mặn", "price": "40k - 75k", "region": "Phổ biến", "desc": "Giòn rụm, hợp trẻ em, học sinh và sinh viên"},
    {"name": "Mì Ý sốt bò bằm", "group": "Món mặn", "price": "45k - 75k", "region": "Quốc tế", "desc": "Vị cà chua ngọt nhẹ, hợp trẻ em và người trẻ"},
    {"name": "Pizza phô mai", "group": "Lẩu & nướng", "price": "80k - 160k", "region": "Quốc tế", "desc": "Béo ngậy phô mai sữa, hợp ăn nhóm"},
    {"name": "Xôi xéo hành phi", "group": "Cơm", "price": "20k - 35k", "region": "Miền Bắc", "desc": "Rẻ, no lâu, hợp học sinh sinh viên"},
    {"name": "Chè khúc bạch", "group": "Tráng miệng", "price": "25k - 40k", "region": "Phổ biến", "desc": "Vị ngọt mát, béo nhẹ từ sữa và hạnh nhân"},
    {"name": "Trà sữa trân châu", "group": "Tráng miệng", "price": "25k - 50k", "region": "Phổ biến", "desc": "Vị ngọt béo, có sữa, hợp giới trẻ"},
    {"name": "Chè bưởi cốt dừa", "group": "Tráng miệng", "price": "20k - 35k", "region": "Miền Nam", "desc": "Vị ngọt thanh, cùi bưởi giòn"},
]

ALL_GROUPS = ["Tất cả", "Món chay", "Món mặn", "Cơm", "Món nước", "Cuốn & khô", "Lẩu & nướng", "Tráng miệng"]


def get_all_dishes():
    merged = {}
    for dish in BASE_DISHES + EXTRA_DISHES:
        key = dish["name"].strip().lower()
        if key not in merged:
            merged[key] = dish
    return list(merged.values())


ALL_DISHES = get_all_dishes()


def parse_min_price(price_str: str) -> int:
    matches = re.findall(r"\d+", str(price_str).lower())
    if not matches:
        return 0
    val = int(matches[0])
    return val * 1000 if val < 1000 else val


# ==========================================
# BANNER TRÊN CÙNG (CÓ VIỀN REN LƯỢN SÓNG)
# ==========================================
st.markdown(
    """
    <div class="lace-top"></div>
    <div class="hero-banner">
        <div class="hero-eyebrow">🍲 THỰC ĐƠN MÓN VIỆT</div>
        <div class="hero-title">Hôm nay ăn gì?</div>
        <p class="hero-sub">Phở nóng, bánh mì giòn, cơm tấm đậm đà... Quay một cái để chọn nhanh món cho hôm nay, rồi xem cách nấu hoặc đặt ngay khi đói.</p>
    </div>
    <div class="lace-bottom"></div>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# THANH NÚT NHÓM MÓN (QUAY TRONG NHÓM MÓN)
# ==========================================
st.markdown(
    "<div style='text-align:center; font-size:0.86rem; font-weight:600; color:#7A695A; margin:14px 0 8px 0;'>🎲 Quay trong nhóm món:</div>",
    unsafe_allow_html=True,
)

cols_row1 = st.columns(7)
for i, grp in enumerate(ALL_GROUPS[:7]):
    with cols_row1[i]:
        btn_type = "primary" if st.session_state["selected_group"] == grp else "secondary"
        if st.button(grp, key=f"grp_{grp}", type=btn_type, use_container_width=True):
            st.session_state["selected_group"] = grp
            st.rerun()

_, col_tm, _ = st.columns([3, 2, 3])
with col_tm:
    grp_tm = ALL_GROUPS[7]
    btn_type = "primary" if st.session_state["selected_group"] == grp_tm else "secondary"
    if st.button(grp_tm, key=f"grp_{grp_tm}", type=btn_type, use_container_width=True):
        st.session_state["selected_group"] = grp_tm
        st.rerun()

# ==========================================
# BỘ LỌC CÁ NHÂN HÓA & TÌM KIẾM
# ==========================================
with st.expander("🎯 Cá nhân hóa & tìm kiếm nâng cao (Sở thích, độ tuổi, dị ứng, ngân sách)", expanded=False):
    search_query = st.text_input(
        "Tìm món theo tên:",
        placeholder="Gõ tên món bạn thèm... (VD: bún bò, phở, lẩu, gà rán...)",
    )
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        st.markdown("**1. Sở thích khẩu vị**")
        pref_cay = st.checkbox("Thích ăn cay 🌶️")
        pref_ngot = st.checkbox("Thích vị ngọt / béo")
        pref_thanh = st.checkbox("Thích thanh đạm / ít dầu mỡ")
        pref_man = st.checkbox("Thích đậm đà / chua cay")

        st.markdown("**2. Độ tuổi**")
        age_group = st.radio(
            "Chọn độ tuổi:",
            ["Tất cả", "Trẻ em / Học sinh", "Sinh viên / Người trẻ", "Người đi làm", "Người lớn tuổi"],
            label_visibility="collapsed",
        )
    with col_p2:
        st.markdown("**3. Chế độ ăn**")
        diet_chay = st.checkbox("Ăn chay / Thuần chay 🥬")
        diet_eatclean = st.checkbox("Eat Clean / Ít tinh bột")
        diet_gym = st.checkbox("Giàu đạm (Tập gym)")

        st.markdown("**4. Món cần tránh (Dị ứng)**")
        allergy_haisan = st.checkbox("Dị ứng hải sản (tôm, cua, mực...)")
        allergy_lac = st.checkbox("Dị ứng đậu phộng / hạt")
        allergy_sua = st.checkbox("Không dung nạp sữa / phô mai")
        allergy_trung = st.checkbox("Dị ứng trứng")
        allergy_bo = st.checkbox("Không ăn thịt bò / heo")

    max_budget = st.select_slider(
        "5. Ngân sách tối đa cho 1 bữa:",
        options=[30000, 50000, 80000, 120000, 200000, 500000],
        value=120000,
        format_func=lambda x: f"≤ {x:,}đ".replace(",", "."),
    )


def loc_mon_theo_nhu_cau(danh_sach_mon):
    ket_qua = []
    grp = st.session_state["selected_group"]

    for mon in danh_sach_mon:
        if grp != "Tất cả" and mon.get("group") != grp:
            continue

        ten = str(mon.get("name", "")).lower()
        mo_ta = str(mon.get("desc", "")).lower()
        loai = str(mon.get("group", "")).lower()
        text = f"{ten} {mo_ta} {loai}"

        if search_query and search_query.strip().lower() not in text:
            continue

        gia_so = parse_min_price(mon.get("price", "0"))
        if gia_so > 0 and gia_so > max_budget:
            continue

        if allergy_haisan and any(k in text for k in ["hải sản", "tôm", "cua", "mực", "ngao", "sò", "cá", "ốc"]):
            continue
        if allergy_lac and any(k in text for k in ["lạc", "đậu phộng", "mè", "hạt điều"]):
            continue
        if allergy_sua and any(k in text for k in ["sữa", "phô mai", "cheese", "kem", "bơ sữa", "trà sữa"]):
            continue
        if allergy_trung and "trứng" in text:
            continue
        if allergy_bo and any(k in text for k in ["bò", "heo", "lợn", "sườn", "thịt"]):
            continue

        if diet_chay and not any(k in text for k in ["chay", "nấm", "đậu", "rau", "salad", "chè", "xôi"]):
            continue
        if diet_eatclean and not any(k in text for k in ["salad", "gỏi", "hấp", "luộc", "ức gà", "cuốn", "cá", "healthy"]):
            continue
        if diet_gym and not any(k in text for k in ["gà", "bò", "trứng", "cá", "tôm", "nướng", "cơm"]):
            continue

        diem = 0
        if pref_cay and any(k in text for k in ["cay", "lẩu", "nướng", "mì cay", "bún bò", "chua cay"]):
            diem += 2
        if pref_ngot and any(k in text for k in ["ngọt", "chè", "trà sữa", "bánh", "xôi", "kem", "mật ong"]):
            diem += 2
        if pref_thanh and any(k in text for k in ["phở", "cháo", "súp", "hấp", "luộc", "cuốn", "salad", "miến"]):
            diem += 2
        if pref_man and any(k in text for k in ["kho", "nướng", "bún đậu", "cơm tấm", "chua cay", "lẩu"]):
            diem += 2

        if age_group == "Trẻ em / Học sinh" and any(k in text for k in ["gà rán", "mì ý", "pizza", "trà sữa", "bánh"]):
            diem += 2
        elif age_group == "Sinh viên / Người trẻ" and gia_so <= 60000:
            diem += 1
        elif age_group == "Người lớn tuổi" and any(k in text for k in ["cháo", "phở", "miến", "súp", "hấp", "chay"]):
            diem += 2

        ket_qua.append((diem, mon))

    ket_qua.sort(key=lambda x: x[0], reverse=True)
    return [mon for _, mon in ket_qua]


# Nút Quay món chính
_, col_spin, _ = st.columns([2, 2, 2])
with col_spin:
    if st.button("🎲 Quay món!", type="primary", use_container_width=True):
        pool = loc_mon_theo_nhu_cau(ALL_DISHES)
        if pool:
            st.session_state["current_dish"] = random.choice(pool)
            st.session_state["show_recipe"] = False
        else:
            st.warning("Chưa có món khớp bộ lọc. Hãy thử bỏ bớt ô tick hoặc tăng ngân sách nhé!")

# ==========================================
# HỘP HIỂN THỊ GỢI Ý HÔM NAY
# ==========================================
dish = st.session_state["current_dish"]
if dish is None:
    st.markdown(
        """
        <div class="suggest-box">
            <div class="suggest-label">Gợi ý hôm nay...</div>
            <div class="suggest-empty">Bấm "Quay món!" để xem hôm nay ăn gì!</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        f"""
        <div class="suggest-box">
            <div class="suggest-label">Gợi ý hôm nay...</div>
            <div class="suggest-dish">🍜 {dish["name"]}</div>
            <div>
                <span class="pill-tag">📍 {dish["region"]}</span>
                <span class="pill-tag">🍽️ {dish["group"]}</span>
                <span class="pill-tag">💰 {dish["price"]}</span>
            </div>
            <p style="color:#6B5B4B !important; margin:10px 0 0 0; font-size:0.95rem;">{dish["desc"]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ==========================================
# KHU VỰC CHỌN ĐỊA ĐIỂM (KHU VỰC CỦA BẠN)
# ==========================================
_, col_loc_lbl, col_loc_sel, col_gps, _ = st.columns([1.2, 1.4, 2.2, 1.2, 1.2])
with col_loc_lbl:
    st.markdown("<div style='padding-top:8px; font-weight:600; font-size:0.88rem; color:#7A695A;'>📍 Khu vực của bạn:</div>", unsafe_allow_html=True)
with col_loc_sel:
    location_choice = st.selectbox(
        "Khu vực",
        ["Hà Nội (Cầu Giấy)", "Hà Nội (Phú Diễn)", "TP. Hồ Chí Minh", "Đà Nẵng", "Huế", "Ninh Bình", "Vĩnh Phúc", "Khác (tự nhập)"],
        label_visibility="collapsed",
    )
with col_gps:
    if st.button("🛰️ GPS", use_container_width=True):
        if get_geolocation is None:
            st.toast("Chưa cài streamlit-js-eval")
        else:
            loc = get_geolocation()
            if loc and "coords" in loc:
                st.session_state["gps_coords"] = f"{loc['coords']['latitude']:.4f},{loc['coords']['longitude']:.4f}"
                st.toast(f"Đã lấy GPS: {st.session_state['gps_coords']}")

if location_choice == "Khác (tự nhập)":
    custom_loc = st.text_input("Nhập quận/huyện/tỉnh:", placeholder="VD: Đà Lạt, Hải Phòng...")
    active_location = custom_loc.strip() or "Hà Nội"
else:
    active_location = st.session_state.get("gps_coords", location_choice)

# ==========================================
# HÀNG 4 NÚT HÀNH ĐỘNG (CÁCH NẤU / SHOPEEFOOD / MAP / LƯU MÓN)
# ==========================================
dish_name = dish["name"] if dish else "món ngon"
map_url = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(f"{dish_name} quán gần {active_location}")
shopee_url = "https://shopeefood.vn/search?q=" + urllib.parse.quote(dish_name)

a1, a2, a3, a4 = st.columns(4)
with a1:
    if st.button("👨‍🍳 Cách nấu", use_container_width=True):
        st.session_state["show_recipe"] = not st.session_state["show_recipe"]
with a2:
    st.link_button("🛵 Đặt ShopeeFood", shopee_url, use_container_width=True)
with a3:
    st.link_button("📍 Tìm quán gần đây", map_url, use_container_width=True)
with a4:
    if st.button("♡ Lưu món", use_container_width=True):
        if dish and dish["name"] not in st.session_state["saved_dishes"]:
            st.session_state["saved_dishes"].append(dish["name"])
            st.toast(f"Đã lưu '{dish['name']}'!")

if st.session_state["show_recipe"] and dish:
    recipe_search = "https://www.google.com/search?q=" + urllib.parse.quote(f"cách nấu {dish['name']} ngon tại nhà")
    st.info(f"**Gợi ý nấu nhanh `{dish['name']}`:** {dish['desc']}.")
    st.link_button(f"Xem công thức chi tiết {dish['name']}", recipe_search)

if st.session_state["saved_dishes"]:
    st.caption("💖 **Món đã lưu:** " + " • ".join(st.session_state["saved_dishes"]))

# ==========================================
# NÚT XEM TẤT CẢ MÓN (THỰC ĐƠN)
# ==========================================
_, col_all, _ = st.columns([2, 2.4, 2])
with col_all:
    if st.button(f"📋 Xem tất cả món ({len(ALL_DISHES)} món)", type="primary", use_container_width=True):
        st.session_state["show_menu"] = not st.session_state["show_menu"]

if st.session_state["show_menu"]:
    filtered_all = loc_mon_theo_nhu_cau(ALL_DISHES)
    st.write(f"Hiển thị **{len(filtered_all)}** món phù hợp:")
    for item in filtered_all:
        c_name, c_price, c_btn = st.columns([3, 1.2, 1.2])
        with c_name:
            st.markdown(f"**{item['name']}** — *{item['group']} · {item['region']}*")
        with c_price:
            st.write(item["price"])
        with c_btn:
            if st.button("Chọn", key=f"pick_{item['name']}"):
                st.session_state["current_dish"] = item
                st.session_state["show_menu"] = False
                st.rerun()
