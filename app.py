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

for k, v in {
    "current_dish": None,
    "selected_group": "Tất cả",
    "saved_dishes": [],
    "show_recipe": False,
    "show_menu": False,
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ==========================================
# CSS GIAO DIỆN ĐÚNG MẪU KEM CHẤM BI & NÂU ẤM
# ==========================================
st.markdown(
    '<link href="https://fonts.googleapis.com/css2?family=Dancing+Script:wght@700&family=Quicksand:wght@500;600;700&display=swap" rel="stylesheet">'
    '<style>'
    ':root { --cream-bg: #F6EFE6; --cream-card: #FFFDF9; --cream-box: #F5ECE1; --brown: #9E7E5F; --brown-dark: #7E6044; --ink: #3B3028; --muted: #8C7A6B; --border: #E5D7C6; }'
    'html, body, .stApp, [data-testid="stAppViewContainer"] { background-color: var(--cream-bg) !important; background-image: radial-gradient(#E6D7C5 1.3px, transparent 1.3px) !important; background-size: 20px 20px !important; color: var(--ink) !important; font-family: "Quicksand", -apple-system, BlinkMacSystemFont, sans-serif !important; -webkit-font-smoothing: antialiased; }'
    '.stApp p, .stApp span, .stApp label, .stApp li, [data-testid="stWidgetLabel"] p, [data-testid="stMarkdownContainer"] p { color: var(--ink) !important; opacity: 1 !important; }'
    '.block-container { max-width: 900px !important; padding-top: 1.2rem !important; padding-bottom: 2.5rem !important; }'
    '.lace-top, .lace-bottom { height: 15px; width: 100%; background-repeat: repeat-x; background-size: 26px 15px; }'
    '.lace-top { background-image: radial-gradient(circle at 13px 15px, transparent 9.5px, #FFFFFF 10px); border-top-left-radius: 18px; border-top-right-radius: 18px; margin-bottom: -1px; }'
    '.lace-bottom { background-image: radial-gradient(circle at 13px 0px, transparent 9.5px, #FFFFFF 10px); border-bottom-left-radius: 18px; border-bottom-right-radius: 18px; margin-top: -1px; }'
    '.hero-wrap { position: relative; background: linear-gradient(110deg, rgba(43, 30, 20, 0.80) 0%, rgba(69, 49, 34, 0.56) 55%, rgba(43, 30, 20, 0.72) 100%), radial-gradient(circle at 72% 45%, #D9A77A 0%, #8C6242 48%, #473121 100%); padding: 44px 36px 56px 36px; box-shadow: 0 10px 26px rgba(59, 48, 40, 0.14); margin-bottom: 0; }'
    '.hero-wrap, .hero-wrap * { color: #FFFFFF !important; }'
    '.hero-eyebrow { font-size: 0.76rem; font-weight: 700; letter-spacing: 1.6px; text-transform: uppercase; opacity: 0.9 !important; margin-bottom: 6px; }'
    '.hero-title { font-family: "Dancing Script", cursive !important; font-size: clamp(2.8rem, 6vw, 4.2rem); font-weight: 700; line-height: 1.08; margin: 0 0 10px 0; text-shadow: 0 2px 10px rgba(0, 0, 0, 0.25); }'
    '.hero-sub { font-size: 0.96rem; max-width: 430px; line-height: 1.55; margin: 0; opacity: 0.95 !important; }'
    '.suggest-box { background-color: var(--cream-box); border: 1.5px solid var(--border); border-radius: 16px; padding: 30px 22px; text-align: center; margin: 14px 0 16px 0; }'
    '.suggest-label { font-size: 0.84rem; color: var(--muted) !important; font-weight: 600; margin-bottom: 4px; }'
    '.suggest-empty { font-style: italic; font-size: 1.02rem; color: var(--muted) !important; margin: 4px 0 0 0; }'
    '.suggest-dish { font-size: 1.65rem; font-weight: 700; color: var(--brown-dark) !important; margin: 6px 0 8px 0; }'
    '.pill-tag { display: inline-block; background: #FFFFFF; border: 1px solid var(--border); color: var(--brown-dark) !important; border-radius: 999px; padding: 3px 12px; font-size: 0.8rem; font-weight: 600; margin: 2px 4px; }'
    '.stButton > button { background-color: #FFFFFF !important; color: var(--ink) !important; border: 1.5px solid var(--border) !important; border-radius: 999px !important; font-weight: 700 !important; font-size: 0.84rem !important; padding: 0.36rem 0.78rem !important; box-shadow: 0 2px 5px rgba(59, 48, 40, 0.04) !important; }'
    '.stButton > button:hover { border-color: var(--brown) !important; background-color: #FBF6F0 !important; }'
    '.stButton > button[kind="primary"], .stButton > button[kind="primary"] * { background-color: var(--brown) !important; border-color: var(--brown) !important; color: #FFFFFF !important; }'
    '.stButton > button[kind="primary"]:hover { background-color: var(--brown-dark) !important; border-color: var(--brown-dark) !important; }'
    '[data-testid="stLinkButton"] > a { background-color: #EFE5D8 !important; color: var(--brown-dark) !important; border: 1.5px solid var(--border) !important; border-radius: 999px !important; font-weight: 700 !important; font-size: 0.84rem !important; }'
    '[data-testid="stLinkButton"] > a:hover { background-color: var(--brown) !important; color: #FFFFFF !important; border-color: var(--brown) !important; }'
    '[data-baseweb="input"] > div, [data-baseweb="select"] > div { background-color: #FFFFFF !important; border-color: var(--border) !important; border-radius: 999px !important; color: var(--ink) !important; }'
    '[data-testid="stExpander"] { background-color: var(--cream-card) !important; border: 1.5px solid var(--border) !important; border-radius: 16px !important; margin-top: 10px; }'
    '</style>',
    unsafe_allow_html=True,
)
import base64
from pathlib import Path

banner_file = next(
    (p for p in ["cat_cookies.jpg", "cat_cookies.png", "cat_cookies.jpeg", "cat_cookies.webp"] if Path(p).exists()),
    None,
)

if banner_file:
    mime = "image/png" if banner_file.endswith(".png") else "image/webp" if banner_file.endswith(".webp") else "image/jpeg"
    b64_banner = base64.b64encode(Path(banner_file).read_bytes()).decode()
    st.markdown(
        f'<style>.hero-wrap {{ background: linear-gradient(110deg, rgba(43, 30, 20, 0.78) 0%, rgba(69, 49, 34, 0.48) 55%, rgba(43, 30, 20, 0.68) 100%), url("data:{mime};base64,{b64_banner}") center/cover no-repeat !important; }}</style>',
        unsafe_allow_html=True,
    )
    st.markdown(
    '<style>'
    '.hero-wrap, .hero-wrap *, .hero-wrap p, .hero-wrap div, .hero-wrap span, .hero-wrap .hero-eyebrow, .hero-wrap .hero-title, .hero-wrap .hero-sub { color: #FFFFFF !important; -webkit-text-fill-color: #FFFFFF !important; opacity: 1 !important; }'
    '.hero-wrap .hero-sub { text-shadow: 0 2px 10px rgba(0, 0, 0, 0.65) !important; font-weight: 600 !important; }'
    '</style>',
    unsafe_allow_html=True,
)
# ==========================================
# DỮ LIỆU MÓN ĂN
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
    {"name": "Phở gà ta", "group": "Món nước", "price": "35k - 55k", "region": "Miền Bắc", "desc": "Nước dùng thanh đạm, ít dầu mỡ, mềm dễ ăn"},
    {"name": "Cháo sườn sụn", "group": "Món nước", "price": "25k - 40k", "region": "Miền Bắc", "desc": "Cháo mềm thanh đạm, hợp trẻ em và người lớn tuổi"},
    {"name": "Miến gà nấm hương", "group": "Món nước", "price": "35k - 50k", "region": "Miền Bắc", "desc": "Thanh đạm, nhẹ bụng, không dầu mỡ"},
    {"name": "Súp gà ngô non", "group": "Món nước", "price": "25k - 40k", "region": "Phổ biến", "desc": "Súp ấm nóng, thanh đạm, dễ tiêu hóa"},
    {"name": "Hủ tiếu Nam Vang", "group": "Món nước", "price": "40k - 60k", "region": "Miền Nam", "desc": "Nước dùng ngọt thanh, có thịt băm, tôm và trứng cút"},
    {"name": "Bún mọc dọc mùng", "group": "Món nước", "price": "35k - 50k", "region": "Miền Bắc", "desc": "Vị thanh mát, dễ ăn sáng hoặc trưa"},
    {"name": "Bún bò Huế", "group": "Món nước", "price": "40k - 65k", "region": "Miền Trung", "desc": "Nước dùng đậm đà, sa tế cay nồng, chả cua và thịt bò"},
    {"name": "Lẩu Thái chua cay", "group": "Lẩu & nướng", "price": "150k - 250k", "region": "Quốc tế", "desc": "Vị chua cay đậm đà, hợp ăn nhóm đông"},
    {"name": "Cánh gà sốt cay", "group": "Món mặn", "price": "50k - 80k", "region": "Quốc tế", "desc": "Đậm đà cay ngọt, hợp sinh viên và người trẻ"},
    {"name": "Bún đậu mắm tôm", "group": "Cuốn & khô", "price": "40k - 65k", "region": "Miền Bắc", "desc": "Đậm đà, có đậu rán, chả cốm, thịt luộc"},
    {"name": "Bò nướng lá lốt", "group": "Lẩu & nướng", "price": "55k - 90k", "region": "Miền Nam", "desc": "Thịt bò băm nướng thơm mùi lá lốt, ăn kèm bún và rau sống"},
    {"name": "Cơm chay thập cẩm", "group": "Món chay", "price": "30k - 50k", "region": "Phổ biến", "desc": "Đậu hũ sốt cà, nấm kho, rau củ luộc thanh đạm"},
    {"name": "Phở chay nấm", "group": "Món chay", "price": "35k - 50k", "region": "Phổ biến", "desc": "Nước dùng rau củ ngọt thanh, nấm đông cô và đậu hũ"},
    {"name": "Bún riêu chay", "group": "Món chay", "price": "30k - 45k", "region": "Phổ biến", "desc": "Chua thanh dịu nhẹ, đậu hũ chiên và nấm"},
    {"name": "Đậu hũ non sốt nấm", "group": "Món chay", "price": "40k - 65k", "region": "Phổ biến", "desc": "Món chay mềm, thanh đạm, không thịt"},
    {"name": "Gỏi cuốn chay", "group": "Món chay", "price": "25k - 40k", "region": "Miền Nam", "desc": "Rau sống, bún, đậu hũ, nấm, chấm tương"},
    {"name": "Salad ức gà nướng", "group": "Cuốn & khô", "price": "45k - 70k", "region": "Phổ biến", "desc": "Eat clean, giàu đạm, ít tinh bột, rau xanh tươi"},
    {"name": "Gỏi cuốn tôm thịt", "group": "Cuốn & khô", "price": "30k - 50k", "region": "Miền Nam", "desc": "Cuốn thanh đạm, ít dầu mỡ, có tôm và thịt luộc"},
    {"name": "Cá hồi áp chảo măng tây", "group": "Món mặn", "price": "110k - 180k", "region": "Quốc tế", "desc": "Eat clean, giàu đạm, cá tươi không dầu mỡ thừa"},
    {"name": "Bún gạo lứt ức gà", "group": "Cuốn & khô", "price": "45k - 65k", "region": "Phổ biến", "desc": "Healthy, ít calo, giàu đạm cho người ăn kiêng"},
    {"name": "Nộm gà xé phay", "group": "Cuốn & khô", "price": "35k - 55k", "region": "Miền Bắc", "desc": "Chua ngọt nhẹ, thanh đạm, ít tinh bột"},
    {"name": "Cơm ức gà luộc", "group": "Cơm", "price": "40k - 55k", "region": "Phổ biến", "desc": "Giàu đạm, ít béo, hợp người tập gym"},
    {"name": "Bò bít tết sốt tiêu đen", "group": "Món mặn", "price": "90k - 150k", "region": "Quốc tế", "desc": "Giàu đạm từ thịt bò, ăn kèm khoai và salad"},
    {"name": "Cơm gà nướng mật ong", "group": "Cơm", "price": "40k - 60k", "region": "Phổ biến", "desc": "Giàu đạm, vị ngọt mặn đậm đà"},
    {"name": "Trứng cuộn thịt băm", "group": "Món mặn", "price": "30k - 45k", "region": "Phổ biến", "desc": "Giàu đạm, dễ ăn, hợp bữa sáng hoặc trưa"},
    {"name": "Gà rán giòn", "group": "Món mặn", "price": "40k - 75k", "region": "Phổ biến", "desc": "Giòn rụm, hợp trẻ em, học sinh và sinh viên"},
    {"name": "Mì Ý sốt bò bằm", "group": "Món mặn", "price": "45k - 75k", "region": "Quốc tế", "desc": "Vị cà chua ngọt nhẹ, hợp trẻ em và người trẻ"},
    {"name": "Pizza phô mai", "group": "Lẩu & nướng", "price": "80k - 160k", "region": "Quốc tế", "desc": "Béo ngậy phô mai sữa, hợp ăn nhóm"},
    {"name": "Xôi xéo hành phi", "group": "Cơm", "price": "20k - 35k", "region": "Miền Bắc", "desc": "Rẻ, no lâu, hợp học sinh sinh viên"},
    {"name": "Chè khúc bạch", "group": "Tráng miệng", "price": "25k - 40k", "region": "Phổ biến", "desc": "Vị ngọt mát, béo nhẹ từ sữa và hạnh nhân"},
    {"name": "Trà sữa trân châu", "group": "Tráng miệng", "price": "25k - 50k", "region": "Phổ biến", "desc": "Vị ngọt béo, có sữa, hợp giới trẻ"},
    {"name": "Chè bưởi cốt dừa", "group": "Tráng miệng", "price": "20k - 35k", "region": "Miền Nam", "desc": "Vị ngọt thanh, cùi bưởi giòn"},
    # --- Bổ sung thêm Tráng miệng ---
    {"name": "Tàu hũ trân châu đường đen", "group": "Tráng miệng", "price": "20k - 35k", "region": "Phổ biến", "desc": "Mềm mịn thanh mát, ăn kèm trân châu dẻo ngọt vị đường đen."},
    {"name": "Sữa chua trân châu Hạ Long", "group": "Tráng miệng", "price": "25k - 40k", "region": "Miền Bắc", "desc": "Sữa chua dẻo mát lạnh kết hợp trân châu cốt dừa béo ngậy."},
    {"name": "Chè thái sầu riêng", "group": "Tráng miệng", "price": "30k - 45k", "region": "Miền Nam", "desc": "Đậm vị sầu riêng, mít, thạch giòn và nước cốt dừa béo."},
    {"name": "Chè đậu đen nước cốt dừa", "group": "Tráng miệng", "price": "15k - 30k", "region": "Phổ biến", "desc": "Đậu đen ninh mềm bùi, chan cốt dừa thơm ngậy, thêm dừa khô."},
    {"name": "Chè sương sa hạt lựu", "group": "Tráng miệng", "price": "20k - 35k", "region": "Miền Nam", "desc": "Nhiều màu sắc bắt mắt, hạt lựu giòn sần sật thanh mát."},
    {"name": "Bánh flan caramel", "group": "Tráng miệng", "price": "15k - 30k", "region": "Phổ biến", "desc": "Béo ngậy trứng sữa, lớp caramel đắng nhẹ thơm lừng."},
    {"name": "Rau câu dừa", "group": "Tráng miệng", "price": "15k - 30k", "region": "Miền Nam", "desc": "Giòn mát vị nước dừa tươi và lớp cốt dừa béo phía trên."},
    {"name": "Kem xôi dừa", "group": "Tráng miệng", "price": "25k - 45k", "region": "Phổ biến", "desc": "Kem dừa mát lạnh ăn kèm xôi lá dứa dẻo và dừa nướng."},
    {"name": "Hoa quả dầm sữa chua", "group": "Tráng miệng", "price": "25k - 40k", "region": "Phổ biến", "desc": "Trái cây tươi theo mùa trộn sữa chua, sữa đặc, đá bào."},
    {"name": "Chè hạt sen long nhãn", "group": "Tráng miệng", "price": "25k - 45k", "region": "Miền Bắc", "desc": "Hạt sen bùi bọc trong cùi nhãn ngọt thanh, mát người."},
    {"name": "Chè bà ba", "group": "Tráng miệng", "price": "20k - 35k", "region": "Miền Nam", "desc": "Khoai môn, đậu xanh, bột báng ninh cốt dừa béo thơm."},
    {"name": "Sương sáo hạt é", "group": "Tráng miệng", "price": "15k - 25k", "region": "Phổ biến", "desc": "Thạch sương sáo thanh nhiệt, hạt é giòn mát nhẹ bụng."},
    {"name": "Bánh chuối nướng", "group": "Tráng miệng", "price": "20k - 35k", "region": "Miền Nam", "desc": "Chuối nếp nướng thơm lừng, chan nước cốt dừa rắc đậu phộng."},
    {"name": "Bánh cam / Bánh rán mật", "group": "Tráng miệng", "price": "15k - 25k", "region": "Miền Bắc", "desc": "Vỏ nếp chiên giòn bọc đường mật, nhân đậu xanh bùi ngọt."},
    {"name": "Tiramisu", "group": "Tráng miệng", "price": "35k - 60k", "region": "Quốc tế", "desc": "Bánh mềm ẩm thơm vị cà phê, cacao và kem phô mai béo nhẹ."},
    {"name": "Panna cotta trái cây", "group": "Tráng miệng", "price": "25k - 45k", "region": "Quốc tế", "desc": "Kem sữa núng nính mềm tan kèm sốt dâu/chanh dây chua ngọt."},
    {"name": "Bingsu xoài / dâu", "group": "Tráng miệng", "price": "50k - 90k", "region": "Quốc tế", "desc": "Đá bào tuyết sữa mịn mát lạnh phủ trái cây tươi."},
    {"name": "Trà đào cam sả", "group": "Tráng miệng", "price": "25k - 45k", "region": "Phổ biến", "desc": "Chua ngọt thanh mát, thơm mùi sả và miếng đào giòn."},
]
LOCAL_SPECIALTIES = {
    # --- MIỀN BẮC (25 tỉnh/thành) ---
    "hà nội": [
        {"name": "Phở Bò Tái Nạm", "group": "Món nước", "price": "40k - 65k", "region": "Hà Nội", "desc": "Nước dùng ninh xương thơm quế hồi, đặc sản kinh kỳ."},
        {"name": "Bún Chả Hà Nội", "group": "Cuốn & khô", "price": "40k - 65k", "region": "Hà Nội", "desc": "Chả nướng than hoa ăn kèm bún rối, nước mắm chua ngọt."},
        {"name": "Bún đậu mắm tôm", "group": "Cuốn & khô", "price": "40k - 65k", "region": "Hà Nội", "desc": "Đậu rán giòn, chả cốm, thịt chân giò luộc, mắm tôm sủi bọt."},
    ],
    "hải phòng": [
        {"name": "Bánh đa cua Hải Phòng", "group": "Món nước", "price": "35k - 55k", "region": "Hải Phòng", "desc": "Sợi bánh đa đỏ dai, gạch cua béo, chả lá lốt."},
        {"name": "Bánh mì que cay", "group": "Cuốn & khô", "price": "15k - 30k", "region": "Hải Phòng", "desc": "Pate béo ngậy, nướng giòn rụm chấm chí chương cay."},
        {"name": "Bún cá cay Hải Phòng", "group": "Món nước", "price": "35k - 55k", "region": "Hải Phòng", "desc": "Cá chiên giòn, chả cá, dọc mùng, vị cay tê ấm bụng."},
    ],
    "quảng ninh": [
        {"name": "Chả mực Hạ Long", "group": "Món mặn", "price": "60k - 120k", "region": "Quảng Ninh", "desc": "Mực giã tay giòn sần sật, thường ăn kèm xôi trắng hoặc bánh cuốn."},
        {"name": "Bún bề bề", "group": "Món nước", "price": "45k - 70k", "region": "Quảng Ninh", "desc": "Nước dùng hải sản ngọt thanh, bề bề tươi chắc thịt."},
        {"name": "Sá sùng xào tỏi", "group": "Món mặn", "price": "120k - 220k", "region": "Quảng Ninh", "desc": "Đặc sản biển Quan Lạn quý hiếm, giòn ngọt tự nhiên."},
    ],
    "bắc ninh": [
        {"name": "Bánh phu thê Đình Bảng", "group": "Tráng miệng", "price": "20k - 40k", "region": "Bắc Ninh", "desc": "Vỏ nếp dẻo trong, nhân đậu xanh dừa nạo thơm ngọt."},
        {"name": "Bún làng Tiền", "group": "Món nước", "price": "25k - 40k", "region": "Bắc Ninh", "desc": "Sợi bún nhỏ dai, nước dùng cua đồng thanh mát."},
        {"name": "Cháo cá Tích Nghi", "group": "Món nước", "price": "30k - 50k", "region": "Bắc Ninh", "desc": "Cháo sánh mịn nấu cá chép, thơm mùi thì là hành lá."},
    ],
    "hưng yên": [
        {"name": "Bún thang lươn Phố Hiến", "group": "Món nước", "price": "35k - 55k", "region": "Hưng Yên", "desc": "Lươn xào nghệ, giò lụa, trứng thái chỉ, nước dùng thanh ngọt."},
        {"name": "Chè sen long nhãn", "group": "Tráng miệng", "price": "25k - 40k", "region": "Hưng Yên", "desc": "Nhãn lồng bọc hạt sen bùi ngọt, thanh mát."},
        {"name": "Gà Đông Tảo hấp", "group": "Món mặn", "price": "150k - 300k", "region": "Hưng Yên", "desc": "Thịt gà chắc ngọt, da giòn đặc trưng."},
    ],
    "hải dương": [
        {"name": "Bánh đậu xanh Hải Dương", "group": "Tráng miệng", "price": "25k - 50k", "region": "Hải Dương", "desc": "Mềm mịn tan ngay trong miệng, hợp uống trà xanh."},
        {"name": "Bún cá rô đồng", "group": "Món nước", "price": "30k - 50k", "region": "Hải Dương", "desc": "Cá rô gỡ xương chiên giòn, nước dùng thanh ngọt rau cải."},
        {"name": "Rươi Tứ Kỳ", "group": "Món mặn", "price": "90k - 160k", "region": "Hải Dương", "desc": "Chả rươi thơm vỏ quýt, thì là, béo ngậy."},
    ],
    "vĩnh phúc": [
        {"name": "Su su Tam Đảo xào tỏi", "group": "Món chay", "price": "40k - 65k", "region": "Vĩnh Phúc", "desc": "Ngọn su su non giòn ngọt đặc trưng khí hậu Tam Đảo."},
        {"name": "Thịt trâu nấu lá lồm", "group": "Món mặn", "price": "120k - 200k", "region": "Vĩnh Phúc", "desc": "Đặc sản vùng núi chua thanh, thơm mùi lá lồm."},
        {"name": "Bánh trùng mật mía", "group": "Tráng miệng", "price": "20k - 35k", "region": "Vĩnh Phúc", "desc": "Bánh nếp dẻo ngọt ấm vị mật mía và gừng tươi."},
    ],
    "bắc giang": [
        {"name": "Mì Chũ xào thịt bò", "group": "Cuốn & khô", "price": "35k - 55k", "region": "Bắc Giang", "desc": "Sợi mì gạo Chũ dai mềm, xào săn cùng rau cải và thịt bò."},
        {"name": "Xôi trứng kiến", "group": "Cơm", "price": "40k - 70k", "region": "Bắc Giang", "desc": "Trứng kiến béo bùi phi hành ăn cùng xôi nếp dẻo."},
        {"name": "Bánh đa Kế", "group": "Tráng miệng", "price": "15k - 30k", "region": "Bắc Giang", "desc": "Bánh đa vừng lạc giòn tan, bùi béo."},
    ],
    "thái nguyên": [
        {"name": "Cơm lam Định Hóa", "group": "Cơm", "price": "25k - 45k", "region": "Thái Nguyên", "desc": "Gạo nếp nướng ống nứa thơm mùi rừng, chấm muối vừng."},
        {"name": "Bánh chưng Bờ Đậu", "group": "Cơm", "price": "30k - 60k", "region": "Thái Nguyên", "desc": "Bánh rền dẻo, nhân thịt mỡ đậu xanh đậm đà."},
        {"name": "Nem chua Đại Từ", "group": "Cuốn & khô", "price": "30k - 50k", "region": "Thái Nguyên", "desc": "Nem gói lá ổi, vị chua thanh cay nhẹ."},
    ],
    "phú thọ": [
        {"name": "Thịt chua Thanh Sơn", "group": "Cuốn & khô", "price": "45k - 80k", "region": "Phú Thọ", "desc": "Thịt lợn lên men thính, cuốn lá sung chấm tương ớt."},
        {"name": "Cọ ỏm Phú Thọ", "group": "Món mặn", "price": "30k - 50k", "region": "Phú Thọ", "desc": "Quả cọ bùi béo, ăn cùng muối vừng hoặc cơm nóng."},
        {"name": "Bánh tai Phú Thọ", "group": "Cuốn & khô", "price": "20k - 35k", "region": "Phú Thọ", "desc": "Bánh gạo hình tai mèo, nhân thịt băm mộc nhĩ."},
    ],
    "lào cai": [
        {"name": "Thắng cố Sa Pa", "group": "Lẩu & nướng", "price": "120k - 220k", "region": "Lào Cai", "desc": "Món đặc sản vùng cao nấu thảo quả, quế, hồi nóng hổi."},
        {"name": "Lẩu cá hồi Sa Pa", "group": "Lẩu & nướng", "price": "180k - 320k", "region": "Lào Cai", "desc": "Cá hồi tươi chắc thịt, ăn kèm rau cải mèo vùng cao."},
        {"name": "Cơm lam Sa Pa", "group": "Cơm", "price": "25k - 45k", "region": "Lào Cai", "desc": "Nếp nương nướng ống tre, chấm muối vừng."},
    ],
    "yên bái": [
        {"name": "Xôi ngũ sắc Mường Lò", "group": "Cơm", "price": "25k - 45k", "region": "Yên Bái", "desc": "Xôi nếp Tú Lệ dẻo thơm nhuộm màu lá rừng tự nhiên."},
        {"name": "Thịt trâu gác bếp", "group": "Cuốn & khô", "price": "150k - 280k", "region": "Yên Bái", "desc": "Thịt trâu tẩm mắc khén hun khói đậm đà."},
        {"name": "Cốm Tú Lệ", "group": "Tráng miệng", "price": "30k - 60k", "region": "Yên Bái", "desc": "Hạt cốm xanh dẻo thơm mùi lúa non."},
    ],
    "tuyên quang": [
        {"name": "Bánh gai Chiêm Hóa", "group": "Tráng miệng", "price": "15k - 30k", "region": "Tuyên Quang", "desc": "Vỏ lá gai đen dẻo, nhân đậu xanh dừa béo ngọt."},
        {"name": "Thịt lợn đen Na Hang", "group": "Lẩu & nướng", "price": "100k - 180k", "region": "Tuyên Quang", "desc": "Thịt thơm săn chắc, nướng hoặc luộc chấm chẩm chéo."},
        {"name": "Gỏi cá bỗng sông Lô", "group": "Món mặn", "price": "120k - 200k", "region": "Tuyên Quang", "desc": "Cá sông thịt chắc, trộn thính gạo và lá rừng."},
    ],
    "hà giang": [
        {"name": "Cháo ấu tẩu", "group": "Món nước", "price": "30k - 50k", "region": "Hà Giang", "desc": "Món cháo nóng ấm vị đắng nhẹ bùi bùi đặc trưng."},
        {"name": "Bánh cuốn trứng Đồng Văn", "group": "Cuốn & khô", "price": "25k - 40k", "region": "Hà Giang", "desc": "Bánh cuốn nóng ăn kèm bát nước ninh xương và trứng."},
        {"name": "Bánh tam giác mạch", "group": "Tráng miệng", "price": "15k - 30k", "region": "Hà Giang", "desc": "Bánh nướng xốp thơm vị hạt tam giác mạch vùng cao."},
    ],
    "cao bằng": [
        {"name": "Bánh cuốn Cao Bằng", "group": "Cuốn & khô", "price": "25k - 40k", "region": "Cao Bằng", "desc": "Ăn kèm nước xương ninh nóng hổi và giò lụa."},
        {"name": "Vịt quay 7 vị", "group": "Lẩu & nướng", "price": "150k - 260k", "region": "Cao Bằng", "desc": "Vịt quay lá mắc mật thơm lừng, da giòn."},
        {"name": "Xôi trám Cao Bằng", "group": "Cơm", "price": "25k - 45k", "region": "Cao Bằng", "desc": "Xôi tím dẻo bùi vị quả trám đen rừng."},
    ],
    "bắc kạn": [
        {"name": "Miến dong Ba Bể", "group": "Món nước", "price": "35k - 55k", "region": "Bắc Kạn", "desc": "Sợi miến dai trong không nát, nấu gà ta rất ngọt."},
        {"name": "Cá nướng hồ Ba Bể", "group": "Lẩu & nướng", "price": "80k - 140k", "region": "Bắc Kạn", "desc": "Cá suối nướng than thơm ngọt tự nhiên."},
        {"name": "Bánh coóc mò", "group": "Tráng miệng", "price": "20k - 35k", "region": "Bắc Kạn", "desc": "Bánh nếp gói hình sừng bò, dẻo thơm chấm mật mía."},
    ],
    "lạng sơn": [
        {"name": "Phở chua Lạng Sơn", "group": "Cuốn & khô", "price": "35k - 55k", "region": "Lạng Sơn", "desc": "Thịt xá xíu, khoai lang chiên, lạc rang và sốt chua ngọt."},
        {"name": "Vịt quay lá mắc mật", "group": "Lẩu & nướng", "price": "150k - 260k", "region": "Lạng Sơn", "desc": "Da vàng giòn, thịt thơm đậm mùi lá mắc mật."},
        {"name": "Khâu nhục Lạng Sơn", "group": "Món mặn", "price": "80k - 140k", "region": "Lạng Sơn", "desc": "Thịt ba chỉ hấp nhừ mềm tan, đậm đà vị tàu xì."},
    ],
    "sơn la": [
        {"name": "Nậm pịa Sơn La", "group": "Lẩu & nướng", "price": "90k - 150k", "region": "Sơn La", "desc": "Món đặc sản vùng Tây Bắc thơm mùi mắc khén."},
        {"name": "Bê chao Mộc Châu", "group": "Món mặn", "price": "120k - 200k", "region": "Sơn La", "desc": "Thịt bê non mềm ngọt, chao dầu cùng sả gừng thơm lừng."},
        {"name": "Cá suối nướng Pa Pỉnh Tộp", "group": "Lẩu & nướng", "price": "100k - 180k", "region": "Sơn La", "desc": "Cá gập nướng mắc khén, rau thơm Tây Bắc."},
    ],
    "điện biên": [
        {"name": "Gà nướng mắc khén", "group": "Lẩu & nướng", "price": "120k - 220k", "region": "Điện Biên", "desc": "Gà bản ướp mắc khén, hạt dổi nướng than thơm nức."},
        {"name": "Xôi nếp nương Điện Biên", "group": "Cơm", "price": "25k - 45k", "region": "Điện Biên", "desc": "Hạt nếp mẩy dẻo thơm, ăn kèm thịt nướng."},
        {"name": "Bắp cải cuốn nhót xanh", "group": "Cuốn & khô", "price": "30k - 50k", "region": "Điện Biên", "desc": "Vị chua chát của nhót xanh chấm chẩm chéo cực lạ miệng."},
    ],
    "lai châu": [
        {"name": "Lợn cắp nách Lai Châu", "group": "Lẩu & nướng", "price": "120k - 220k", "region": "Lai Châu", "desc": "Thịt săn chắc bì giòn, nướng hoặc hấp lá rừng."},
        {"name": "Xôi tím Lai Châu", "group": "Cơm", "price": "25k - 45k", "region": "Lai Châu", "desc": "Xôi nhuộm màu cây khẩu cắm thơm dẻo."},
        {"name": "Cá bống vùi tro", "group": "Lẩu & nướng", "price": "80k - 140k", "region": "Lai Châu", "desc": "Cá suối ướp mắc khén gói lá dong vùi tro nóng."},
    ],
    "hòa bình": [
        {"name": "Cơm lam Hòa Bình", "group": "Cơm", "price": "25k - 45k", "region": "Hòa Bình", "desc": "Nếp nương nướng ống nứa ăn kèm muối vừng."},
        {"name": "Lợn mán thui luộc", "group": "Món mặn", "price": "110k - 190k", "region": "Hòa Bình", "desc": "Thịt ngọt thơm, bày trên lá chuối kèm hạt dổi."},
        {"name": "Cá nướng sông Đà", "group": "Lẩu & nướng", "price": "100k - 180k", "region": "Hòa Bình", "desc": "Cá tươi chắc thịt nướng kẹp tre trên than hồng."},
    ],
    "hà nam": [
        {"name": "Bánh cuốn Phủ Lý", "group": "Cuốn & khô", "price": "30k - 45k", "region": "Hà Nam", "desc": "Bánh cuốn tráng mỏng ăn kèm chả nướng than hoa."},
        {"name": "Cá kho làng Vũ Đại", "group": "Món mặn", "price": "120k - 220k", "region": "Hà Nam", "desc": "Cá trắm đen kho niêu đất nhừ xương, đậm đà."},
        {"name": "Bún cá rô đồng Hà Nam", "group": "Món nước", "price": "30k - 45k", "region": "Hà Nam", "desc": "Nước dùng thanh ngọt, cá rô giòn rụm."},
    ],
    "nam định": [
        {"name": "Phở bò Nam Định", "group": "Món nước", "price": "35k - 60k", "region": "Nam Định", "desc": "Bánh phở dai, nước dùng đậm đà vị gừng và nước mắm."},
        {"name": "Bún đũa Nam Định", "group": "Món nước", "price": "25k - 40k", "region": "Nam Định", "desc": "Sợi bún to nấu riêu cua béo ngậy."},
        {"name": "Bánh xíu páo", "group": "Cuốn & khô", "price": "15k - 30k", "region": "Nam Định", "desc": "Vỏ ngàn lớp giòn xốp, nhân thịt xá xíu trứng cút."},
    ],
    "thái bình": [
        {"name": "Bún bung Thái Bình", "group": "Món nước", "price": "30k - 45k", "region": "Thái Bình", "desc": "Nước dùng chân giò, dọc mùng, hoa chuối và mọc thịt."},
        {"name": "Canh cá Quỳnh Côi", "group": "Món nước", "price": "30k - 50k", "region": "Thái Bình", "desc": "Bánh đa sợi mảnh, cá rô đồng rim nghệ thơm béo."},
        {"name": "Bánh cáy làng Nguyễn", "group": "Tráng miệng", "price": "25k - 45k", "region": "Thái Bình", "desc": "Ngọt bùi vị nếp cái hoa vàng, lạc, vừng và gừng."},
    ],
    "ninh bình": [
        {"name": "Cơm cháy Ninh Bình", "group": "Cơm", "price": "40k - 80k", "region": "Ninh Bình", "desc": "Cơm cháy giòn tan rưới sốt dê đậm đà."},
        {"name": "Thịt dê tái chanh", "group": "Lẩu & nướng", "price": "120k - 200k", "region": "Ninh Bình", "desc": "Dê núi thơm mềm, chấm tương bần gừng sả."},
        {"name": "Miến lươn Ninh Bình", "group": "Món nước", "price": "35k - 55k", "region": "Ninh Bình", "desc": "Lươn đồng chiên giòn hoặc xào mềm, nước dùng ngọt."},
    ],

    # --- MIỀN TRUNG & TÂY NGUYÊN (19 tỉnh/thành) ---
    "thanh hóa": [
        {"name": "Nem chua Thanh Hóa", "group": "Cuốn & khô", "price": "25k - 45k", "region": "Thanh Hóa", "desc": "Giòn sần sật, chua cay thơm tỏi ớt lá đinh lăng."},
        {"name": "Bánh cuốn Thanh Hóa", "group": "Cuốn & khô", "price": "25k - 40k", "region": "Thanh Hóa", "desc": "Nhân thịt tôm băm, chấm nước mắm nóng."},
        {"name": "Chả tôm Thanh Hóa", "group": "Lẩu & nướng", "price": "35k - 55k", "region": "Thanh Hóa", "desc": "Tôm tươi gói bánh phở nướng kẹp tre chấm nước mắm chua ngọt."},
    ],
    "nghệ an": [
        {"name": "Súp lươn Nghệ An", "group": "Món nước", "price": "35k - 55k", "region": "Nghệ An", "desc": "Lươn đồng cay thơm nghệ hành tăm, ăn cùng bánh mì hoặc bánh mướt."},
        {"name": "Cháo lươn Vinh", "group": "Món nước", "price": "35k - 55k", "region": "Nghệ An", "desc": "Cháo nấu loãng cay ấm bụng, thịt lươn săn chắc."},
        {"name": "Bánh mướt Nghệ An", "group": "Cuốn & khô", "price": "20k - 35k", "region": "Nghệ An", "desc": "Bánh trắng mịn ăn kèm xáo vịt hoặc súp lươn."},
    ],
    "hà tĩnh": [
        {"name": "Kẹo cu đơ Hà Tĩnh", "group": "Tráng miệng", "price": "20k - 40k", "region": "Hà Tĩnh", "desc": "Bánh đa vừng giòn kẹp mật mía, lạc rang và gừng cay."},
        {"name": "Gỏi cá đục", "group": "Món mặn", "price": "80k - 140k", "region": "Hà Tĩnh", "desc": "Cá đục tươi trộn gia vị, cuốn bánh đa nem rau sống."},
        {"name": "Bún bò Đò Trai", "group": "Món nước", "price": "30k - 50k", "region": "Hà Tĩnh", "desc": "Sợi bún to, thịt bò nạm mềm ngọt đậm đà."},
    ],
    "quảng bình": [
        {"name": "Cháo canh Quảng Bình", "group": "Món nước", "price": "30k - 45k", "region": "Quảng Bình", "desc": "Sợi bánh canh gạo/mì ăn kèm cá lóc, tôm và ram giòn."},
        {"name": "Bánh bột lọc Quảng Bình", "group": "Cuốn & khô", "price": "25k - 40k", "region": "Quảng Bình", "desc": "Bánh trong veo nhân tôm thịt mộc nhĩ, chấm mắm ớt."},
        {"name": "Đẻn biển nướng", "group": "Lẩu & nướng", "price": "90k - 160k", "region": "Quảng Bình", "desc": "Đặc sản biển Nhật Lệ nướng sả ớt thơm lừng."},
    ],
    "quảng trị": [
        {"name": "Bún hến Mai Xá", "group": "Món nước", "price": "25k - 40k", "region": "Quảng Trị", "desc": "Vị ngọt của chắt chắt, cay nồng gừng ớt."},
        {"name": "Cháo vạc giường", "group": "Món nước", "price": "25k - 40k", "region": "Quảng Trị", "desc": "Sợi bột gạo dai mềm nấu cá lóc đồng."},
        {"name": "Thịt trâu lá trơng", "group": "Lẩu & nướng", "price": "120k - 200k", "region": "Quảng Trị", "desc": "Thịt trâu nướng thơm cay đặc trưng lá trơng."},
    ],
    "thừa thiên huế": [
        {"name": "Bún bò Huế", "group": "Món nước", "price": "35k - 60k", "region": "Huế", "desc": "Đậm đà mắm ruốc, sả cây, sa tế cay nồng, chả cua."},
        {"name": "Cơm hến Huế", "group": "Cơm", "price": "20k - 35k", "region": "Huế", "desc": "Hến xào thơm, tóp mỡ, đậu phộng rang, mắm ruốc cay nhẹ."},
        {"name": "Bánh bèo - nậm - lọc", "group": "Cuốn & khô", "price": "25k - 45k", "region": "Huế", "desc": "Món ăn trứ danh xứ Huế, chấm nước mắm ớt xanh."},
    ],
    "đà nẵng": [
        {"name": "Mì Quảng Gà", "group": "Món nước", "price": "35k - 55k", "region": "Đà Nẵng", "desc": "Sợi mì vàng nghệ, nước dùng sền sệt, bánh tráng mè nướng."},
        {"name": "Bánh tráng cuốn thịt heo", "group": "Cuốn & khô", "price": "50k - 85k", "region": "Đà Nẵng", "desc": "Thịt heo hai đầu da, rau sống tươi, chấm mắm nêm."},
        {"name": "Bún chả cá Đà Nẵng", "group": "Món nước", "price": "35k - 55k", "region": "Đà Nẵng", "desc": "Chả cá thu dai ngọt, nước dùng chua ngọt bí đỏ."},
    ],
    "quảng nam": [
        {"name": "Cao lầu Hội An", "group": "Cuốn & khô", "price": "35k - 55k", "region": "Quảng Nam", "desc": "Sợi mì dai, thịt xá xíu, tóp mỡ giòn và rau sống Trà Quế."},
        {"name": "Cơm gà Hội An", "group": "Cơm", "price": "35k - 60k", "region": "Quảng Nam", "desc": "Cơm nấu nước luộc gà vàng óng, gà xé trộn hành răm."},
        {"name": "Bánh mì Phượng Hội An", "group": "Cuốn & khô", "price": "25k - 40k", "region": "Quảng Nam", "desc": "Đầy ắp nhân thịt nướng, pate, nước sốt đậm đà."},
    ],
    "quảng ngãi": [
        {"name": "Don Quảng Ngãi", "group": "Món nước", "price": "20k - 35k", "region": "Quảng Ngãi", "desc": "Nước luộc con don ngọt thanh, ăn kèm bánh tráng nướng."},
        {"name": "Cá bống sông Trà kho tiêu", "group": "Món mặn", "price": "70k - 120k", "region": "Quảng Ngãi", "desc": "Cá kho keo mặn ngọt cay thơm ăn cùng cơm nóng."},
        {"name": "Ram bắp Quảng Ngãi", "group": "Cuốn & khô", "price": "25k - 45k", "region": "Quảng Ngãi", "desc": "Cuốn ram nhân bắp non giòn rụm, thơm ngọt."},
    ],
    "bình định": [
        {"name": "Bánh hỏi cháo lòng", "group": "Cuốn & khô", "price": "35k - 55k", "region": "Bình Định", "desc": "Bánh hỏi mềm mịn ăn kèm lòng heo luộc và cháo loãng."},
        {"name": "Bún chả cá Quy Nhơn", "group": "Món nước", "price": "30k - 50k", "region": "Bình Định", "desc": "Chả cá thu chiên/hấp dai ngọt, nước dùng thanh."},
        {"name": "Nem chợ Huyện", "group": "Cuốn & khô", "price": "30k - 50k", "region": "Bình Định", "desc": "Nem chua nướng thơm lừng, cuốn bánh tráng rau sống."},
    ],
    "phú yên": [
        {"name": "Mắt cá ngừ đại dương", "group": "Món mặn", "price": "60k - 110k", "region": "Phú Yên", "desc": "Hầm thuốc bắc trong thố đất, béo bùi bổ dưỡng."},
        {"name": "Bánh hỏi lòng heo", "group": "Cuốn & khô", "price": "35k - 55k", "region": "Phú Yên", "desc": "Bánh hỏi mỡ hành ăn cùng lòng heo nóng hổi."},
        {"name": "Cơm gà Phú Yên", "group": "Cơm", "price": "35k - 55k", "region": "Phú Yên", "desc": "Cơm vàng thơm, gà ta luộc mềm, đồ chua hành tím."},
    ],
    "khánh hòa": [
        {"name": "Bún chả cá Nha Trang", "group": "Món nước", "price": "35k - 55k", "region": "Khánh Hòa", "desc": "Chả cá dai ngọt, sứa giòn, nước dùng thanh từ cá biển."},
        {"name": "Nem nướng Ninh Hòa", "group": "Cuốn & khô", "price": "40k - 70k", "region": "Khánh Hòa", "desc": "Nem nướng cuốn bánh tráng ram giòn, chấm tương nếp."},
        {"name": "Bánh căn Nha Trang", "group": "Món mặn", "price": "30k - 50k", "region": "Khánh Hòa", "desc": "Bánh căn mực, tôm nóng hổi chấm mắm nêm hoặc mắm ngọt."},
    ],
    "ninh thuận": [
        {"name": "Bánh canh chả cá Phan Rang", "group": "Món nước", "price": "25k - 45k", "region": "Ninh Thuận", "desc": "Nước dùng cá biển ngọt đậm, chả cá thơm tiêu."},
        {"name": "Cơm gà Phan Rang", "group": "Cơm", "price": "35k - 55k", "region": "Ninh Thuận", "desc": "Gà luộc chặt miếng, cơm dẻo thơm, nước chấm ớt tỏi."},
        {"name": "Dông nướng Ninh Thuận", "group": "Lẩu & nướng", "price": "90k - 160k", "region": "Ninh Thuận", "desc": "Thịt dông thơm ngọt nướng muối ớt."},
    ],
    "bình thuận": [
        {"name": "Bánh quai vạc Phan Thiết", "group": "Cuốn & khô", "price": "20k - 35k", "region": "Bình Thuận", "desc": "Bánh trong dẻo nhân tôm thịt, rắc hành phi chan mắm ớt."},
        {"name": "Gỏi cá mai Phan Thiết", "group": "Món mặn", "price": "70k - 120k", "region": "Bình Thuận", "desc": "Cá mai tươi trộn thính, chấm nước lèo đậu phộng."},
        {"name": "Lẩu thả Mũi Né", "group": "Lẩu & nướng", "price": "150k - 280k", "region": "Bình Thuận", "desc": "Món lẩu cá mai trình bày đẹp mắt trong bẹ hoa chuối."},
    ],
    "kon tum": [
        {"name": "Gỏi lá Kon Tum", "group": "Cuốn & khô", "price": "90k - 160k", "region": "Kon Tum", "desc": "Cuốn hơn 40 loại lá rừng cùng thịt luộc, tôm, chấm hèm."},
        {"name": "Phở khô Kon Tum", "group": "Cuốn & khô", "price": "35k - 55k", "region": "Kon Tum", "desc": "Phở hai tô trộn tương đen, ăn kèm tô nước dùng bò."},
        {"name": "Heo quay Măng Đen", "group": "Lẩu & nướng", "price": "120k - 200k", "region": "Kon Tum", "desc": "Heo bản quay giòn bì, thơm mùi lá rừng."},
    ],
    "gia lai": [
        {"name": "Phở khô Gia Lai", "group": "Cuốn & khô", "price": "35k - 55k", "region": "Gia Lai", "desc": "Đặc sản phở hai tô trộn tương đen đặc trưng phố núi."},
        {"name": "Bún mắm cua Gia Lai", "group": "Món nước", "price": "25k - 40k", "region": "Gia Lai", "desc": "Mùi thơm nồng đặc trưng, ăn kèm da heo chiên giòn."},
        {"name": "Gà nướng cơm lam Pleiku", "group": "Lẩu & nướng", "price": "140k - 240k", "region": "Gia Lai", "desc": "Gà ta nướng mật ong ăn cùng cơm lam dẻo."},
    ],
    "đắk lắk": [
        {"name": "Bún đỏ Buôn Ma Thuột", "group": "Món nước", "price": "30k - 45k", "region": "Đắk Lắk", "desc": "Sợi bún to đỏ gạch cua, trứng cút, chả viên, rau cần."},
        {"name": "Gà nướng Bản Đôn", "group": "Lẩu & nướng", "price": "150k - 260k", "region": "Đắk Lắk", "desc": "Gà thả vườn nướng muối ớt, chấm muối é."},
        {"name": "Bánh ướt thịt nướng", "group": "Cuốn & khô", "price": "35k - 55k", "region": "Đắk Lắk", "desc": "Tự cuốn bánh ướt chồng đĩa cùng thịt nướng và xoài xanh."},
    ],
    "đắk nông": [
        {"name": "Lẩu lá rừng Đắk Nông", "group": "Lẩu & nướng", "price": "120k - 200k", "region": "Đắk Nông", "desc": "Hội tụ nhiều loại lá rừng Tây Nguyên thanh mát."},
        {"name": "Cá lăng sông Sêrêpốk", "group": "Lẩu & nướng", "price": "150k - 280k", "region": "Đắk Nông", "desc": "Thịt cá ngọt chắc, nấu lẩu măng chua hoặc nướng."},
        {"name": "Cơm lam Đắk Nông", "group": "Cơm", "price": "25k - 45k", "region": "Đắk Nông", "desc": "Gạo nếp dẻo nướng ống nứa thơm mùi khói."},
    ],
    "lâm đồng": [
        {"name": "Lẩu gà lá é", "group": "Lẩu & nướng", "price": "150k - 250k", "region": "Lâm Đồng", "desc": "Ấm nóng giữa trời lạnh Đà Lạt, vị lá é thơm cay thanh."},
        {"name": "Bánh căn Đà Lạt", "group": "Món mặn", "price": "30k - 50k", "region": "Lâm Đồng", "desc": "Bánh căn trứng nóng hổi chấm xíu mại hành lá."},
        {"name": "Bánh ướt lòng gà", "group": "Cuốn & khô", "price": "35k - 55k", "region": "Lâm Đồng", "desc": "Bánh ướt dẻo ăn kèm gà xé, lòng gà và mắm chua ngọt."},
    ],

    # --- MIỀN NAM (19 tỉnh/thành) ---
    "tp. hồ chí minh": [
        {"name": "Cơm Tấm Sườn Bì Chả", "group": "Cơm", "price": "35k - 65k", "region": "TP. Hồ Chí Minh", "desc": "Sườn nướng mật ong, bì, chả trứng, mỡ hành."},
        {"name": "Hủ tiếu Nam Vang", "group": "Món nước", "price": "40k - 60k", "region": "TP. Hồ Chí Minh", "desc": "Nước dùng ngọt thanh, thịt băm, tôm, trứng cút."},
        {"name": "Bánh mì Sài Gòn", "group": "Cuốn & khô", "price": "20k - 40k", "region": "TP. Hồ Chí Minh", "desc": "Ổ giòn đầy ắp chả lụa, thịt nguội, đồ chua, pate."},
    ],
    "bà rịa - vũng tàu": [
        {"name": "Bánh khọt Vũng Tàu", "group": "Món mặn", "price": "40k - 70k", "region": "Vũng Tàu", "desc": "Vỏ giòn rụm, nhân tôm tươi, mỡ hành, cuốn rau sống."},
        {"name": "Lẩu cá đuối", "group": "Lẩu & nướng", "price": "150k - 260k", "region": "Vũng Tàu", "desc": "Nước lẩu măng chua đậm đà, thịt cá đuối sụn giòn."},
        {"name": "Gỏi cá mai Vũng Tàu", "group": "Món mặn", "price": "80k - 140k", "region": "Vũng Tàu", "desc": "Cá mai trộn thính, cuốn bánh tráng chấm sốt đậu phộng."},
    ],
    "bình dương": [
        {"name": "Bánh bèo bì Mỹ Liên", "group": "Cuốn & khô", "price": "30k - 50k", "region": "Bình Dương", "desc": "Bánh bèo dẻo phủ đậu xanh, bì heo, đồ chua mỡ hành."},
        {"name": "Gỏi gà măng cụt", "group": "Cuốn & khô", "price": "90k - 160k", "region": "Bình Dương", "desc": "Đặc sản mùa hè thanh mát, măng cụt xanh giòn ngọt."},
        {"name": "Bò nhúng mắm ruốc", "group": "Lẩu & nướng", "price": "140k - 240k", "region": "Bình Dương", "desc": "Nước lẩu mắm ruốc sả ớt thơm lừng."},
    ],
    "bình phước": [
        {"name": "Gỏi hạt điều", "group": "Cuốn & khô", "price": "60k - 100k", "region": "Bình Phước", "desc": "Hạt điều rang béo bùi trộn tôm thịt và rau thơm."},
        {"name": "Lá nhíp xào tỏi", "group": "Món chay", "price": "45k - 75k", "region": "Bình Phước", "desc": "Đọt lá nhíp rừng non mềm ngọt, bùi nhẹ."},
        {"name": "Ve sầu sữa chiên giòn", "group": "Món mặn", "price": "80k - 140k", "region": "Bình Phước", "desc": "Đặc sản mùa hè béo ngậy giòn tan."},
    ],
    "đồng nai": [
        {"name": "Gỏi bưởi Tân Triều", "group": "Cuốn & khô", "price": "60k - 110k", "region": "Đồng Nai", "desc": "Tép bưởi mọng nước trộn tôm thịt chua ngọt."},
        {"name": "Gà hấp bưởi", "group": "Món mặn", "price": "160k - 280k", "region": "Đồng Nai", "desc": "Thịt gà mềm ngọt thấm hương vỏ bưởi thơm dịu."},
        {"name": "Dơi xào lăn", "group": "Món mặn", "price": "120k - 200k", "region": "Đồng Nai", "desc": "Món nhậu đặc sản Long Khánh đậm đà."},
    ],
    "tây ninh": [
        {"name": "Bánh canh Trảng Bàng", "group": "Món nước", "price": "40k - 65k", "region": "Tây Ninh", "desc": "Sợi bánh canh dai, giò heo luộc mềm, nước dùng trong ngọt."},
        {"name": "Bánh tráng phơi sương cuốn thịt", "group": "Cuốn & khô", "price": "55k - 90k", "region": "Tây Ninh", "desc": "Cuốn rau rừng Tây Ninh cùng thịt luộc, chấm mắm nêm."},
        {"name": "Bò tơ Tây Ninh nướng", "group": "Lẩu & nướng", "price": "130k - 220k", "region": "Tây Ninh", "desc": "Thịt bò tơ mềm ngọt nướng mọi hoặc nướng lụi sả."},
    ],
    "long an": [
        {"name": "Lẩu mắm Long An", "group": "Lẩu & nướng", "price": "150k - 260k", "region": "Long An", "desc": "Đậm đà hương mắm miền Tây, đầy ắp rau đồng cá tôm."},
        {"name": "Canh chua cá chốt", "group": "Món nước", "price": "60k - 100k", "region": "Long An", "desc": "Vị chua thanh bông súng, thịt cá chốt béo mềm."},
        {"name": "Bánh tét Long An", "group": "Cơm", "price": "35k - 70k", "region": "Long An", "desc": "Nếp dẻo thơm, nhân đậu xanh thịt mỡ béo ngậy."},
    ],
    "tiền giang": [
        {"name": "Hủ tiếu Mỹ Tho", "group": "Món nước", "price": "35k - 55k", "region": "Tiền Giang", "desc": "Sợi hủ tiếu nhỏ dai giòn, nước dùng xương ngọt thanh."},
        {"name": "Cá lóc nướng trui", "group": "Lẩu & nướng", "price": "120k - 200k", "region": "Tiền Giang", "desc": "Cuốn bánh tráng rau sống, chấm mắm nêm."},
        {"name": "Cháo cá lóc rau đắng", "group": "Món nước", "price": "40k - 65k", "region": "Tiền Giang", "desc": "Cháo nóng hổi thanh mát cùng rau đắng đồng."},
    ],
    "bến tre": [
        {"name": "Cơm dừa Bến Tre", "group": "Cơm", "price": "45k - 75k", "region": "Bến Tre", "desc": "Cơm nấu nước dừa trong trái dừa xiêm, béo thơm."},
        {"name": "Gỏi củ hũ dừa tôm thịt", "group": "Cuốn & khô", "price": "65k - 110k", "region": "Bến Tre", "desc": "Củ hũ dừa giòn ngọt tự nhiên, trộn chua ngọt."},
        {"name": "Bánh xèo ốc gạo", "group": "Món mặn", "price": "45k - 80k", "region": "Bến Tre", "desc": "Bánh xèo miền Tây béo nước cốt dừa, nhân ốc gạo."},
    ],
    "trà vinh": [
        {"name": "Bún nước lèo Trà Vinh", "group": "Món nước", "price": "35k - 55k", "region": "Trà Vinh", "desc": "Hương vị mắm bò hóc Khmer đặc trưng, cá lóc, heo quay."},
        {"name": "Bánh tét Trà Cuôn", "group": "Cơm", "price": "40k - 70k", "region": "Trà Vinh", "desc": "Nếp dẻo xanh lá bồ ngót, nhân thịt mỡ trứng muối."},
        {"name": "Bún suông Trà Vinh", "group": "Món nước", "price": "35k - 55k", "region": "Trà Vinh", "desc": "Chả tôm dạng suông dài, nước dùng me chua nhẹ."},
    ],
    "vĩnh long": [
        {"name": "Cá tai tượng chiên xù", "group": "Món mặn", "price": "150k - 250k", "region": "Vĩnh Long", "desc": "Vảy cá chiên giòn tan, cuốn bánh tráng chấm mắm me."},
        {"name": "Chuột đồng nướng lu", "group": "Lẩu & nướng", "price": "90k - 150k", "region": "Vĩnh Long", "desc": "Đặc sản mùa nước nổi, thịt ngọt mềm."},
        {"name": "Bánh tráng nem Cù Lao Lục Sĩ", "group": "Cuốn & khô", "price": "30k - 50k", "region": "Vĩnh Long", "desc": "Bánh dẻo thơm vị nước cốt dừa."},
    ],
    "đồng tháp": [
        {"name": "Hủ tiếu Sa Đéc", "group": "Món nước", "price": "35k - 55k", "region": "Đồng Tháp", "desc": "Sợi hủ tiếu bột gạo mềm dai, nước dùng ngọt."},
        {"name": "Cơm gói lá sen", "group": "Cơm", "price": "45k - 80k", "region": "Đồng Tháp", "desc": "Cơm hạt sen hấp lá sen thơm ngát đặc trưng Tháp Mười."},
        {"name": "Lẩu cá linh bông điên điển", "group": "Lẩu & nướng", "price": "150k - 250k", "region": "Đồng Tháp", "desc": "Món lẩu chua miền Tây mùa nước nổi."},
    ],
    "an giang": [
        {"name": "Bún cá Long Xuyên", "group": "Món nước", "price": "30k - 50k", "region": "An Giang", "desc": "Nước dùng vàng nghệ thơm ngải bún, cá lóc, bông điên điển."},
        {"name": "Cơm tấm Long Xuyên", "group": "Cơm", "price": "30k - 50k", "region": "An Giang", "desc": "Thịt nướng và bì trứng thái sợi nhỏ chan nước mắm kẹo."},
        {"name": "Bánh bò thốt nốt", "group": "Tráng miệng", "price": "20k - 35k", "region": "An Giang", "desc": "Xốp mềm, ngọt thanh mùi đường thốt nốt."},
    ],
    "kiên giang": [
        {"name": "Bún quậy Phú Quốc", "group": "Món nước", "price": "40k - 70k", "region": "Kiên Giang", "desc": "Chả tôm cá tươi quết trực tiếp, tự pha nước chấm tắc ớt."},
        {"name": "Gỏi cá trích Phú Quốc", "group": "Món mặn", "price": "80k - 140k", "region": "Kiên Giang", "desc": "Cá trích tươi trộn dừa nạo, cuốn bánh tráng chấm mắm đậu."},
        {"name": "Bún kèn Hà Tiên", "group": "Món nước", "price": "30k - 50k", "region": "Kiên Giang", "desc": "Nước dùng cá biển béo ngậy nước cốt dừa và ngũ vị hương."},
    ],
    "cần thơ": [
        {"name": "Lẩu vịt nấu chao", "group": "Lẩu & nướng", "price": "150k - 260k", "region": "Cần Thơ", "desc": "Vịt hầm khoai môn béo bùi thơm nồng mùi chao."},
        {"name": "Bánh cống Cần Thơ", "group": "Món mặn", "price": "25k - 45k", "region": "Cần Thơ", "desc": "Vỏ giòn nhân đậu xanh thịt băm tôm, cuốn rau sống."},
        {"name": "Nem nướng Cái Răng", "group": "Cuốn & khô", "price": "35k - 60k", "region": "Cần Thơ", "desc": "Nem nướng thơm béo ăn cùng bánh hỏi, rau sống."},
    ],
    "hậu giang": [
        {"name": "Chả cá thác lác", "group": "Món mặn", "price": "70k - 120k", "region": "Hậu Giang", "desc": "Thịt cá dai ngọt tự nhiên, chiên giòn hoặc nấu lẩu khổ qua."},
        {"name": "Bánh xèo bông điên điển", "group": "Món mặn", "price": "40k - 70k", "region": "Hậu Giang", "desc": "Vỏ vàng giòn, nhân tép đồng và bông điên điển."},
        {"name": "Đọt choại luộc chấm kho quẹt", "group": "Món mặn", "price": "45k - 75k", "region": "Hậu Giang", "desc": "Rau đồng giòn nhớt nhẹ ăn cùng kho quẹt tóp mỡ."},
    ],
    "sóc trăng": [
        {"name": "Bún nước lèo Sóc Trăng", "group": "Món nước", "price": "35k - 55k", "region": "Sóc Trăng", "desc": "Đậm đà mắm cá sặc, sả, ngải bún, heo quay giòn bì."},
        {"name": "Bánh pía Sóc Trăng", "group": "Tráng miệng", "price": "25k - 50k", "region": "Sóc Trăng", "desc": "Vỏ ngàn lớp thơm sầu riêng, đậu xanh trứng muối."},
        {"name": "Bún gỏi dà", "group": "Món nước", "price": "35k - 55k", "region": "Sóc Trăng", "desc": "Nước dùng chua ngọt từ me và tương hột, tôm thịt tươi."},
    ],
    "bạc liêu": [
        {"name": "Bánh tằm Ngan Dừa", "group": "Cuốn & khô", "price": "25k - 45k", "region": "Bạc Liêu", "desc": "Sợi bánh tằm béo nước cốt dừa, ăn cùng bì và xíu mại."},
        {"name": "Bún bò cay Bạc Liêu", "group": "Món nước", "price": "35k - 55k", "region": "Bạc Liêu", "desc": "Nước dùng cay nồng sả ớt nghệ, thịt bò hầm mềm."},
        {"name": "Lẩu mắm Bạc Liêu", "group": "Lẩu & nướng", "price": "150k - 260k", "region": "Bạc Liêu", "desc": "Mùi mắm cá đồng thơm nồng, ăn kèm rau vườn."},
    ],
    "cà mau": [
        {"name": "Cua Cà Mau hấp bia", "group": "Món mặn", "price": "200k - 350k", "region": "Cà Mau", "desc": "Cua biển thịt chắc gạch béo, chấm muối tiêu chanh."},
        {"name": "Lẩu mắm U Minh", "group": "Lẩu & nướng", "price": "150k - 260k", "region": "Cà Mau", "desc": "Đặc sản trứ danh vùng rừng U Minh với cá đồng và rau rừng."},
        {"name": "Bánh tầm cay Cà Mau", "group": "Cuốn & khô", "price": "30k - 50k", "region": "Cà Mau", "desc": "Sợi bánh tầm chan nước cà ri gà cay thơm béo."},
    ],
}

def get_local_specialties(location_text: str):
    loc = str(location_text or "").lower().strip()
    if not loc:
        return []
    aliases = {
        "cầu giấy": "hà nội", "phú diễn": "hà nội",
        "sài gòn": "tp. hồ chí minh", "tphcm": "tp. hồ chí minh", "hồ chí minh": "tp. hồ chí minh", "hcm": "tp. hồ chí minh",
        "huế": "thừa thiên huế", "hội an": "quảng nam", "tam đảo": "vĩnh phúc",
        "đà lạt": "lâm đồng", "nha trang": "khánh hòa", "phan thiết": "bình thuận",
        "mũi né": "bình thuận", "phan rang": "ninh thuận", "quy nhơn": "bình định",
        "phú quốc": "kiên giang", "sa pa": "lào cai", "sapa": "lào cai",
        "hạ long": "quảng ninh", "vũng tàu": "bà rịa - vũng tàu",
        "buôn ma thuột": "đắk lắk", "bmt": "đắk lắk", "mộc châu": "sơn la",
        "vinh": "nghệ an", "mỹ tho": "tiền giang", "sa đéc": "đồng tháp",
    }
    for kw, target in aliases.items():
        if kw in loc:
            return LOCAL_SPECIALTIES[target]
    for city, dishes in LOCAL_SPECIALTIES.items():
        if city in loc or loc in city:
            return dishes
    return []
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
# THANH TRÊN: NÚT THỰC ĐƠN GÓC PHẢI
# ==========================================
_, col_top_menu = st.columns([6, 1.3])
with col_top_menu:
    if st.button("📖 Thực đơn", type="primary", use_container_width=True, key="top_menu_btn"):
        st.session_state["show_menu"] = not st.session_state["show_menu"]

# ==========================================
# BANNER CHÍNH + VIỀN REN LƯỢN SÓNG
# ==========================================
st.markdown(
    """
    <div class="lace-top"></div>
    <div class="hero-wrap">
        <div class="hero-eyebrow">🍲 THỰC ĐƠN MÓN VIỆT</div>
        <div class="hero-title">Hôm nay ăn gì?</div>
        <p class="hero-sub">Phở nóng, bánh mì giòn, cơm tấm đậm đà... Quay một cái để chọn nhanh món cho hôm nay, rồi xem cách nấu hoặc đặt ngay khi đói.</p>
    </div>
    <div class="lace-bottom"></div>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# THANH NHÓM MÓN (7 NÚT HÀNG 1 + 1 NÚT GIỮA)
# ==========================================
st.markdown(
    "<div style='text-align:center; font-size:0.86rem; font-weight:600; color:#8C7A6B; margin:14px 0 8px 0;'>🎲 Quay trong nhóm món:</div>",
    unsafe_allow_html=True,
)

row1 = st.columns(7)
for i, grp in enumerate(ALL_GROUPS[:7]):
    with row1[i]:
        btype = "primary" if st.session_state["selected_group"] == grp else "secondary"
        if st.button(grp, key=f"grp_{grp}", type=btype, use_container_width=True):
            st.session_state["selected_group"] = grp
            st.rerun()

_, mid_col, _ = st.columns([3, 2, 3])
with mid_col:
    grp_tm = ALL_GROUPS[7]
    btype = "primary" if st.session_state["selected_group"] == grp_tm else "secondary"
    if st.button(grp_tm, key=f"grp_{grp_tm}", type=btype, use_container_width=True):
        st.session_state["selected_group"] = grp_tm
        st.rerun()

# ==========================================
# BỘ LỌC CÁ NHÂN HÓA (GỌN TRONG EXPANDER)
# ==========================================
with st.expander("🎯 Cá nhân hóa & tìm kiếm (Khẩu vị, độ tuổi, chế độ ăn, dị ứng, ngân sách)", expanded=False):
    search_query = st.text_input("Tìm món:", placeholder="Gõ tên món bạn thèm...")
    p1, p2 = st.columns(2)
    with p1:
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
    with p2:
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
        text = f"{mon.get('name', '')} {mon.get('desc', '')} {mon.get('group', '')}".lower()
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


# Nút Quay món! chính
_, spin_col, _ = st.columns([2.2, 1.8, 2.2])
with spin_col:
    if st.button("🎲 Quay món!", type="primary", use_container_width=True, key="main_spin"):
        pool = loc_mon_theo_nhu_cau(ALL_DISHES)
        if pool:
            st.session_state["current_dish"] = random.choice(pool)
            st.session_state["show_recipe"] = False
        else:
            st.warning("Chưa có món khớp bộ lọc. Hãy thử bỏ bớt ô tick hoặc tăng ngân sách nhé!")

# ==========================================
# HỘP GỢI Ý HÔM NAY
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
            <p style="color:#6B5B4B !important; margin:10px 0 0 0; font-size:0.94rem;">{dish["desc"]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ==========================================
# HÀNG 4 NÚT HÀNH ĐỘNG
# ==========================================
dish_name = dish["name"] if dish else "món ngon"
# Khu vực mặc định (cho link map bên dưới)
_, lbl_c, sel_c, gps_c, _ = st.columns([1, 1.4, 2.4, 1.1, 1])
with lbl_c:
    st.markdown("<div style='padding-top:7px; font-size:0.86rem; font-weight:600; color:#8C7A6B;'>📍 Khu vực của bạn:</div>", unsafe_allow_html=True)
with sel_c:
    location_choice = st.selectbox(
        "Khu vực",
        ["Hà Nội (Cầu Giấy)", "Hà Nội (Phú Diễn)", "TP. Hồ Chí Minh", "Đà Nẵng", "Huế", "Ninh Bình", "Vĩnh Phúc", "Khác (tự nhập)"],
        index=0,
        label_visibility="collapsed",
    )
with gps_c:
    if st.button("🛰️ GPS", use_container_width=True):
        if get_geolocation is None:
            st.toast("Chưa cài streamlit-js-eval")
        else:
            loc = get_geolocation()
            if loc and "coords" in loc:
                st.session_state["gps_coords"] = f"{loc['coords']['latitude']:.4f},{loc['coords']['longitude']:.4f}"
                st.toast(f"Đã lấy GPS: {st.session_state['gps_coords']}")

if location_choice == "Khác (tự nhập)":
    custom_loc = st.text_input("Nhập địa điểm:", placeholder="VD: Đà Lạt, Hải Phòng...")
    active_location = custom_loc.strip() or "Hà Nội"
else:
    active_location = st.session_state.get("gps_coords", location_choice)
specialties = get_local_specialties(active_location)
if specialties:
    st.markdown(f"**✨ Đặc sản gợi ý tại {active_location}:**")
    sp_cols = st.columns(min(len(specialties), 4))
    for i, sp in enumerate(specialties):
        with sp_cols[i % len(sp_cols)]:
            if st.button(f"📍 {sp['name']}", key=f"sp_{active_location}_{i}", use_container_width=True):
                st.session_state["current_dish"] = sp
                st.session_state["show_recipe"] = False
                st.rerun()
elif location_choice == "Khác (tự nhập)" and custom_loc.strip():
    map_local_url = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(f"đặc sản {active_location}")
    st.info(f"Chưa có danh sách đặc sản sẵn cho **{active_location}** — bạn có thể xem nhanh quán nổi tiếng quanh đó:")
    st.link_button(f"🔍 Tìm đặc sản {active_location} trên Maps", map_local_url)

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
    st.info(f"**Gợi ý nấu `{dish['name']}`:** {dish['desc']}.")
    st.link_button(f"Xem công thức chi tiết {dish['name']}", recipe_search)

if st.session_state["saved_dishes"]:
    st.caption("💖 **Món đã lưu:** " + " • ".join(st.session_state["saved_dishes"]))

# ==========================================
# NÚT XEM TẤT CẢ MÓN (THỰC ĐƠN)
# ==========================================
_, all_col, _ = st.columns([1.8, 2.4, 1.8])
with all_col:
    if st.button(f"📋 Xem tất cả món (thực đơn)", type="primary", use_container_width=True, key="bottom_menu_btn"):
        st.session_state["show_menu"] = not st.session_state["show_menu"]

if st.session_state["show_menu"]:
    filtered_all = loc_mon_theo_nhu_cau(ALL_DISHES)
    st.write(f"Hiển thị **{len(filtered_all)}** món phù hợp:")
    for item in filtered_all:
        c_name, c_price, c_btn = st.columns([3.2, 1.2, 1])
        with c_name:
            st.markdown(f"**{item['name']}** — *{item['group']} · {item['region']}*")
        with c_price:
            st.write(item["price"])
        with c_btn:
            if st.button("Chọn", key=f"pick_{item['name']}"):
                st.session_state["current_dish"] = item
                st.session_state["show_menu"] = False
                st.rerun()
