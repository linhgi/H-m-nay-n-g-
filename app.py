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
]
LOCAL_SPECIALTIES = {
    "hà nội": [
        {"name": "Phở Bò Tái Nạm", "group": "Món nước", "price": "40k - 65k", "region": "Hà Nội", "desc": "Đặc sản kinh kỳ với nước dùng ninh xương thơm quế hồi."},
        {"name": "Bún Chả Hà Nội", "group": "Cuốn & khô", "price": "40k - 65k", "region": "Hà Nội", "desc": "Chả nướng than hoa ăn kèm bún rối, nước mắm chua ngọt."},
        {"name": "Bún đậu mắm tôm", "group": "Cuốn & khô", "price": "40k - 65k", "region": "Hà Nội", "desc": "Đậu rán giòn, chả cốm, thịt chân giò luộc, mắm tôm sủi bọt."},
        {"name": "Chả cá Lã Vọng", "group": "Món mặn", "price": "90k - 150k", "region": "Hà Nội", "desc": "Cá lăng ướp nghệ riềng nướng thơm, xào thì là hành lá."},
    ],
    "huế": [
        {"name": "Bún bò Huế", "group": "Món nước", "price": "35k - 60k", "region": "Huế", "desc": "Đậm đà mắm ruốc, sả cây, sa tế cay nồng, chả cua."},
        {"name": "Cơm hến Huế", "group": "Cơm", "price": "20k - 35k", "region": "Huế", "desc": "Hến xào thơm, tóp mỡ, đậu phộng rang, mắm ruốc cay nhẹ."},
        {"name": "Bánh bèo - nậm - lọc", "group": "Cuốn & khô", "price": "25k - 45k", "region": "Huế", "desc": "Món ăn vặt trứ danh xứ Huế, chấm nước mắm ớt xanh."},
        {"name": "Chè hẻm Huế", "group": "Tráng miệng", "price": "15k - 30k", "region": "Huế", "desc": "Đa dạng chè bột lọc heo quay, chè bắp, chè đậu ngự."},
    ],
    "đà nẵng": [
        {"name": "Mì Quảng Gà", "group": "Món nước", "price": "35k - 55k", "region": "Đà Nẵng", "desc": "Sợi mì vàng nghệ, nước dùng sền sệt, bánh tráng mè nướng."},
        {"name": "Bánh tráng cuốn thịt heo", "group": "Cuốn & khô", "price": "50k - 85k", "region": "Đà Nẵng", "desc": "Thịt heo hai đầu da, rau sống tươi, chấm mắm nêm."},
        {"name": "Bún chả cá Đà Nẵng", "group": "Món nước", "price": "35k - 55k", "region": "Đà Nẵng", "desc": "Chả cá thu dai ngọt, nước dùng chua ngọt bí đỏ cà chua."},
        {"name": "Bánh xèo nem lụi", "group": "Cuốn & khô", "price": "40k - 70k", "region": "Đà Nẵng", "desc": "Vỏ giòn rụm, nhân tôm thịt, nước lèo gan đậu phộng."},
    ],
    "hồ chí minh": [
        {"name": "Cơm Tấm Sườn Bì Chả", "group": "Cơm", "price": "35k - 65k", "region": "TP. Hồ Chí Minh", "desc": "Sườn nướng mật ong, bì, chả trứng, mỡ hành và nước mắm kẹo."},
        {"name": "Hủ tiếu Nam Vang", "group": "Món nước", "price": "40k - 60k", "region": "TP. Hồ Chí Minh", "desc": "Nước dùng ngọt thanh, thịt băm, tôm, trứng cút."},
        {"name": "Bánh mì Sài Gòn", "group": "Cuốn & khô", "price": "20k - 40k", "region": "TP. Hồ Chí Minh", "desc": "Ổ giòn đầy ắp chả lụa, thịt nguội, đồ chua, sốt bơ pate."},
        {"name": "Bột chiên trứng", "group": "Món mặn", "price": "25k - 40k", "region": "TP. Hồ Chí Minh", "desc": "Bột chiên giòn rụm ngoài mềm trong, ăn kèm đu đủ bào."},
    ],
    "đà lạt": [
        {"name": "Bánh căn Đà Lạt", "group": "Món mặn", "price": "30k - 50k", "region": "Đà Lạt", "desc": "Bánh căn trứng nóng hổi chấm nước mắm xíu mại hành lá."},
        {"name": "Lẩu gà lá é", "group": "Lẩu & nướng", "price": "150k - 250k", "region": "Đà Lạt", "desc": "Ấm nóng giữa trời lạnh, vị lá é thơm cay thanh mát."},
        {"name": "Bánh tráng nướng", "group": "Cuốn & khô", "price": "20k - 35k", "region": "Đà Lạt", "desc": "Pizza Đà Lạt với trứng cút, hành lá, xúc xích, phô mai."},
        {"name": "Bánh ướt lòng gà", "group": "Cuốn & khô", "price": "35k - 55k", "region": "Đà Lạt", "desc": "Bánh ướt dẻo ăn kèm gà xé, lòng gà và nước mắm chua ngọt."},
    ],
    "ninh bình": [
        {"name": "Cơm cháy Ninh Bình", "group": "Cơm", "price": "40k - 80k", "region": "Ninh Bình", "desc": "Cơm cháy giòn tan rưới sốt dê đậm đà hoặc chà bông."},
        {"name": "Thịt dê tái chanh", "group": "Lẩu & nướng", "price": "120k - 200k", "region": "Ninh Bình", "desc": "Đặc sản dê núi thơm mềm, chấm tương bần gừng sả."},
        {"name": "Miến lươn Ninh Bình", "group": "Món nước", "price": "35k - 55k", "region": "Ninh Bình", "desc": "Lươn đồng chiên giòn hoặc xào mềm, nước dùng ngọt thanh."},
        {"name": "Bún mọc Kim Sơn", "group": "Món nước", "price": "30k - 45k", "region": "Ninh Bình", "desc": "Mọc thịt dai giòn, nước dùng thanh nhẹ dễ ăn."},
    ],
    "vĩnh phúc": [
        {"name": "Thịt trâu nấu lá lồm", "group": "Món mặn", "price": "120k - 200k", "region": "Vĩnh Phúc", "desc": "Món đặc sản vùng núi chua thanh, thơm mùi lá lồm."},
        {"name": "Su su Tam Đảo xào tỏi", "group": "Món chay", "price": "40k - 65k", "region": "Vĩnh Phúc", "desc": "Ngọn su su non giòn ngọt đặc trưng khí hậu Tam Đảo."},
        {"name": "Cá thính Lập Thạch", "group": "Món mặn", "price": "60k - 100k", "region": "Vĩnh Phúc", "desc": "Cá ướp thính lên men chua nhẹ, rán thơm giòn."},
        {"name": "Bánh trùng mật mía", "group": "Tráng miệng", "price": "20k - 35k", "region": "Vĩnh Phúc", "desc": "Bánh nếp dẻo ngọt ấm vị mật mía và gừng tươi."},
    ],
    "hải phòng": [
        {"name": "Bánh đa cua Hải Phòng", "group": "Món nước", "price": "35k - 55k", "region": "Hải Phòng", "desc": "Sợi bánh đa đỏ dai, gạch cua béo, chả lá lốt, tóp mỡ."},
        {"name": "Bánh mì que cay", "group": "Cuốn & khô", "price": "15k - 30k", "region": "Hải Phòng", "desc": "Pate béo ngậy, nướng giòn rụm chấm chí chương cay."},
        {"name": "Bún cá cay Hải Phòng", "group": "Món nước", "price": "35k - 55k", "region": "Hải Phòng", "desc": "Cá chiên giòn, chả cá, dọc mùng, vị cay tê ấm bụng."},
    ],
}


def get_local_specialties(location_text: str):
    loc = str(location_text or "").lower().strip()
    if not loc:
        return []
    # Khớp theo tên tỉnh/thành hoặc từ khóa phổ biến
    aliases = {
        "cầu giấy": "hà nội",
        "phú diễn": "hà nội",
        "sài gòn": "hồ chí minh",
        "tphcm": "hồ chí minh",
        "tp. hồ chí minh": "hồ chí minh",
        "tam đảo": "vĩnh phúc",
    }
    for kw, target in aliases.items():
        if kw in loc:
            return LOCAL_SPECIALTIES[target]
    for city, dishes in LOCAL_SPECIALTIES.items():
        if city in loc:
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
