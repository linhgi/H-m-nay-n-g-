import random
import urllib.parse
import streamlit as st
with st.expander("🎯 Cá nhân hóa theo sở thích & sức khỏe (Tick chọn)", expanded=False):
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
            horizontal=False,
            label_visibility="collapsed"
        )

    with col_p2:
        st.markdown("**3. Chế độ ăn**")
        diet_chay = st.checkbox("Ăn chay / Thuần chay 🥬")
        diet_eatclean = st.checkbox("Eat Clean / Ít tinh bột (Low-carb)")
        diet_gym = st.checkbox("Giàu đạm (Tập gym)")

        st.markdown("**4. Món cần tránh (Dị ứng)**")
        allergy_haisan = st.checkbox("Dị ứng hải sản (tôm, cua, mực...)")
        allergy_lac = st.checkbox("Dị ứng đậu phộng / hạt")
        allergy_sua = st.checkbox("Không dung nạp sữa / phô mai")
        allergy_trung = st.checkbox("Dị ứng trứng")
        allergy_bo = st.checkbox("Không ăn thịt bò / heo")

    st.markdown("**5. Ngân sách (số tiền dự kiến)**")
    max_budget = st.select_slider(
        "Chọn mức tiền tối đa cho 1 bữa:",
        options=[30000, 50000, 80000, 120000, 200000, 500000],
        value=80000,
        format_func=lambda x: f"≤ {x:,}đ".replace(",", ".")
    )

# ==========================================
# HÀM LỌC MÓN THEO CÁC Ô ĐÃ TICK
# ==========================================
def loc_mon_theo_nhu_cau(danh_sach_mon, dia_diem=""):
    ket_qua = []

    for mon in danh_sach_mon:
        # Gộp thông tin món thành chữ thường để dễ kiểm tra từ khóa
        ten = str(mon.get("name", mon.get("ten", ""))).lower()
        mo_ta = str(mon.get("desc", mon.get("mo_ta", ""))).lower()
        loai = str(mon.get("category", mon.get("loai", ""))).lower()
        text = f"{ten} {mo_ta} {loai}"

        # Lấy giá tối thiểu của món (từ chuỗi kiểu "40k - 65k")
        gia_str = str(mon.get("price", mon.get("gia", "0"))).lower()
        gia_so = 0
        import re
        so_tim_thay = re.findall(r"\d+", gia_str)
        if so_tim_thay:
            gia_dau = int(so_tim_thay[0])
            gia_so = gia_dau * 1000 if gia_dau < 1000 else gia_dau

        # 1. Lọc theo ngân sách
        if gia_so > 0 and gia_so > max_budget:
            continue

        # 2. Lọc theo dị ứng (loại bỏ ngay nếu dính từ khóa)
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

        # 3. Lọc theo chế độ ăn
        if diet_chay and not any(k in text for k in ["chay", "nấm", "đậu", "rau", "salad", "chè", "xôi"]):
            continue
        if diet_eatclean and not any(k in text for k in ["salad", "gỏi", "hấp", "luộc", "ức gà", "cuốn", "cá", "healthy"]):
            continue
        if diet_gym and not any(k in text for k in ["gà", "bò", "trứng", "cá", "tôm", "nướng", "cơm"]):
            continue

        # 4. Chấm điểm ưu tiên theo khẩu vị & độ tuổi
        diem = 0
        if pref_cay and any(k in text for k in ["cay", "lẩu", "nướng", "mì cay", "bún bò", "chua cay"]):
            diem += 2
        if pref_ngot and any(k in text for k in ["ngọt", "chè", "trà sữa", "bánh", "xôi", "kem", "nướng mật ong"]):
            diem += 2
        if pref_thanh and any(k in text for k in ["phở", "cháo", "súp", "hấp", "luộc", "cuốn", "salad", "miến"]):
            diem += 2
        if pref_man and any(k in text for k in ["kho", "nướng", "bún đậu", "cơm tấm", "chua cay", "lẩu"]):
            diem += 2

        if age_group == "Trẻ em / Học sinh" and any(k in text for k in ["gà rán", "mì ý", "pizza", "xúc xích", "trà sữa", "bánh"]):
            diem += 2
        elif age_group == "Sinh viên / Người trẻ" and gia_so <= 60000:
            diem += 1
        elif age_group == "Người lớn tuổi" and any(k in text for k in ["cháo", "phở", "miến", "súp", "hấp", "chay"]):
            diem += 2

        ket_qua.append((diem, mon))

    # Sắp xếp món hợp gu nhất lên đầu
    ket_qua.sort(key=lambda x: x[0], reverse=True)
    return [mon for _, mon in ket_qua]

if st.button("✨ Gợi ý món & quán gần nhất theo nhu cầu", use_container_width=True):
    # Tự dò tên biến danh sách món phổ biến trong app
    ds_mon_goc = None
    for ten_bien in ["DISHES", "dishes", "MENU", "menu", "FOODS", "foods", "MON_AN", "mon_an"]:
        if ten_bien in globals() and isinstance(globals()[ten_bien], (list, tuple)):
            ds_mon_goc = globals()[ten_bien]
            break

    # Tự dò biến địa điểm nếu có
    vi_tri = "gần đây"
    for ten_loc in ["location_input", "dia_diem", "location", "user_location"]:
        if ten_loc in globals() and isinstance(globals()[ten_loc], str) and globals()[ten_loc].strip():
            vi_tri = globals()[ten_loc].strip()
            break

    if not ds_mon_goc:
        st.error("Chưa tìm thấy biến danh sách món trong app. Bạn kiểm tra lại tên biến ở đầu file `app.py` nhé.")
    else:
        ds_phu_hop = loc_mon_theo_nhu_cau(ds_mon_goc, vi_tri)

        if not ds_phu_hop:
            st.warning("Chưa tìm thấy món khớp hoàn toàn với tất cả điều kiện bạn tick. Hãy thử bỏ bớt vài ô hoặc tăng ngân sách nhé!")
        else:
            st.success(f"Tìm thấy {len(ds_phu_hop)} món phù hợp! Dưới đây là 3 gợi ý sát nhu cầu nhất:")
            for mon in ds_phu_hop[:3]:
                ten_mon = mon.get("name", mon.get("ten", "Món ngon"))
                gia_mon = mon.get("price", mon.get("gia", "Đang cập nhật"))

                tu_khoa_map = urllib.parse.quote(f"{ten_mon} quán gần {vi_tri}")
                map_url = f"https://www.google.com/maps/search/?api=1&query={tu_khoa_map}"

                st.markdown(f"**🍜 {ten_mon}** — 💰 *{gia_mon}*")
                st.link_button(f"📍 Tìm quán {ten_mon} gần nhất", map_url)
from streamlit_js_eval import get_geolocation

st.set_page_config(
    page_title="Hôm Nay Ăn Gì? 🍊",
    page_icon="🍜",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
/* Giữ chữ đậm rõ nét trên điện thoại */
html, body, .stApp {
    color: #1A120B !important;
    -webkit-font-smoothing: antialiased;
}
[data-testid="stWidgetLabel"] p,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] label,
.stMarkdown p {
    color: #1A120B !important;
    opacity: 1 !important;
}
/* Giữ chữ trắng trên banner cam và nút cam */
.hero-box, .hero-box *,
.stButton > button, .stButton > button * {
    color: #FFFFFF !important;
}
    @import url('https://fonts.googleapis.com/css2?family=Quicksand:wght@500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Quicksand', sans-serif;
    }

    .stApp {
        background-color: #FFF7F2;
    }

    .hero-box {
        background: linear-gradient(135deg, #FF6B35 0%, #EE4D2D 100%);
        padding: 25px;
        border-radius: 25px;
        color: white;
        text-align: center;
        box-shadow: 0 8px 20px rgba(238, 77, 45, 0.25);
        margin-bottom: 18px;
    }
    .hero-box h1 {
        color: white !important;
        margin: 0;
        font-size: 2.3rem;
        font-weight: 700;
    }
    .hero-box p {
        font-size: 1.05rem;
        opacity: 0.95;
        margin-top: 8px;
        margin-bottom: 0;
    }

    div[data-testid="stTextInput"] input {
        border-radius: 25px;
        border: 2px solid #FFB399;
        padding: 12px 20px;
        background-color: white;
        font-size: 1rem;
    }
    div[data-testid="stTextInput"] input:focus {
        border-color: #EE4D2D;
        box-shadow: 0 0 0 3px rgba(238, 77, 45, 0.15);
    }

    .food-card {
        background: white;
        border-radius: 24px;
        padding: 24px;
        border: 2px solid #FFE2D6;
        box-shadow: 0 10px 25px rgba(238, 77, 45, 0.08);
        margin-bottom: 20px;
    }
    .badge {
        display: inline-block;
        background-color: #FFF0EB;
        color: #EE4D2D;
        padding: 5px 14px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 700;
        margin-right: 8px;
        margin-bottom: 6px;
        border: 1px solid #FFD0C2;
    }
    .shop-card {
        background: #FFFBF8;
        border-radius: 18px;
        padding: 16px 20px;
        border-left: 5px solid #EE4D2D;
        margin-bottom: 12px;
        box-shadow: 0 3px 10px rgba(0,0,0,0.03);
    }

    .stButton > button {
        background: linear-gradient(135deg, #FF7B47 0%, #EE4D2D 100%);
        color: white !important;
        border: none;
        border-radius: 50px;
        padding: 10px 24px;
        font-weight: 700;
        font-size: 1rem;
        box-shadow: 0 4px 12px rgba(238, 77, 45, 0.3);
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(238, 77, 45, 0.4);
        color: white !important;
    }

    [data-testid="stSidebar"] {
        background-color: #FFF0EB;
        border-right: 2px dashed #FFD0C2;
    }
</style>
""",
    unsafe_allow_html=True,
)

# --- 24 MÓN CÓ CÔNG THỨC CHI TIẾT (ĐÃ TÁCH CHUẨN VÙNG MIỀN & LOẠI MÓN) ---
CORE_FOODS = [
    {
        "name": "Phở Bò Tái Lăn",
        "search_kw": "Phở bò",
        "region": "Miền Bắc",
        "type": "Món nước",
        "price": "40k - 65k",
        "emoji": "🍜",
        "tags": ["hà nội", "cầu giấy", "hoàn kiếm", "đống đa", "ba đình", "vĩnh phúc"],
        "desc": "Nước dùng béo ngậy, thịt bò xào tỏi thơm lừng, ăn kèm quẩy giòn rụm.",
        "ingredients": [
            "300g thịt bò thăn", "200g bánh phở", "1 củ tỏi, gừng, hành lá, rau mùi",
            "Nước dùng xương bò", "Gia vị: nước mắm, tiêu, tương ớt",
        ],
        "steps": [
            "Thịt bò thái mỏng, ướp với chút tỏi băm, gừng và nước mắm trong 15 phút.",
            "Chần bánh phở qua nước sôi rồi cho vào tô.",
            "Phi thơm tỏi trên chảo lửa lớn, cho thịt bò vào đảo nhanh tay cho vừa chín tới (tái lăn).",
            "Xếp thịt bò lên trên bánh phở, chan nước dùng nóng hổi, rắc hành lá và thưởng thức.",
        ],
    },
    {
        "name": "Bún Chả Hà Nội",
        "search_kw": "Bún chả",
        "region": "Miền Bắc",
        "type": "Món bún",
        "price": "35k - 55k",
        "emoji": "🥩",
        "tags": ["hà nội", "cầu giấy", "hoàn kiếm", "đống đa", "tây hồ"],
        "desc": "Chả viên và thịt ba chỉ nướng thơm phức, chấm nước mắm chua ngọt đu đủ xanh.",
        "ingredients": [
            "300g thịt ba chỉ + 200g thịt nạc vai xay", "500g bún tươi",
            "Đu đủ xanh, cà rốt, tỏi, ớt, rau sống", "Nước mắm, đường, giấm, hành tím, nước hàng",
        ],
        "steps": [
            "Ướp thịt ba chỉ và thịt xay với hành tím, nước mắm, tiêu, chút đường và nước hàng.",
            "Nặn thịt xay thành viên tròn, nướng ở 180°C trong 15 phút bằng nồi chiên không dầu hoặc than hoa.",
            "Pha nước chấm tỷ lệ 1 mắm : 1 đường : 1 giấm : 4 nước ấm, thêm tỏi ớt và đu đủ cà rốt.",
            "Bày bún, rau sống và chả ra đĩa, ăn kèm nước chấm ấm.",
        ],
    },
    {
        "name": "Bún Đậu Mắm Tôm",
        "search_kw": "Bún đậu mắm tôm",
        "region": "Miền Bắc",
        "type": "Món bún",
        "price": "35k - 60k",
        "emoji": "🥢",
        "tags": ["hà nội", "cầu giấy", "bắc ninh", "hải dương"],
        "desc": "Đậu rán giòn rụm, chả cốm dẻo thơm, thịt chân giò luộc chấm mắm tôm đánh bông.",
        "ingredients": [
            "3 bìa đậu hũ mơ, 500g bún lá", "200g thịt chân giò, 150g chả cốm",
            "Mắm tôm ngon, quất (tắc), đường, ớt, dầu nóng", "Kinh giới, tía tô, dưa chuột",
        ],
        "steps": [
            "Thịt chân giò bó chặt, luộc chín rồi ngâm nước đá cho giòn, thái lát mỏng.",
            "Đậu hũ cắt miếng vừa ăn, chiên ngập dầu vàng giòn. Chiên vàng chả cốm.",
            "Pha mắm tôm với đường, nước cốt quất, đánh bông rồi rưới 1 thìa dầu sôi vào.",
            "Xếp tất cả ra mẹt và thưởng thức.",
        ],
    },
    {
        "name": "Bún Riêu Cua",
        "search_kw": "Bún riêu cua",
        "region": "Miền Bắc",
        "type": "Món nước",
        "price": "35k - 55k",
        "emoji": "🦀",
        "tags": ["hà nội", "nam định", "thái bình", "hải phòng"],
        "desc": "Nước dùng chua thanh từ giấm bỗng và cà chua, đầy ắp riêu cua béo, đậu rán và giò tai.",
        "ingredients": [
            "300g cua đồng xay", "500g bún tươi", "3 quả cà chua, 2 bìa đậu hũ, giấm bỗng",
            "Hành lá, rau sống, mắm tôm (tùy thích)",
        ],
        "steps": [
            "Lọc nước cua bỏ bã, đun lửa nhỏ cho riêu đóng tảng rồi vớt riêng.",
            "Phi thơm hành tím, xào cà chua cho mềm rồi cho vào nồi nước cua, nêm giấm bỗng và gia vị.",
            "Chiên vàng đậu hũ. Xếp bún, đậu, riêu cua vào tô rồi chan nước dùng nóng hổi.",
        ],
    },
    {
        "name": "Xôi Xéo Gà Xé",
        "search_kw": "Xôi xéo",
        "region": "Miền Bắc",
        "type": "Món cơm",
        "price": "25k - 45k",
        "emoji": "🍚",
        "tags": ["hà nội", "hoàn kiếm", "đống đa"],
        "desc": "Xôi nếp dẻo thơm màu vàng nghệ, đậu xanh tán mịn, hành phi giòn rụm và gà xé đậm đà.",
        "ingredients": [
            "300g gạo nếp, 100g đậu xanh không vỏ", "200g thịt gà luộc xé",
            "Bột nghệ, hành khô phi giòn, mỡ gà",
        ],
        "steps": [
            "Ngâm gạo nếp với bột nghệ 4 tiếng, đồ chín. Đậu xanh hấp chín rồi giã/tán mịn, nắm tròn.",
            "Xào nhanh gà xé với chút gia vị và hành phi.",
            "Xới xôi ra bát, thái mỏng đậu xanh lên trên, thêm gà xé, rưới mỡ gà và hành phi.",
        ],
    },
    {
        "name": "Bánh Cuốn Nóng Chả Quế",
        "search_kw": "Bánh cuốn nóng",
        "region": "Miền Bắc",
        "type": "Món bún",
        "price": "30k - 45k",
        "emoji": "🥟",
        "tags": ["hà nội", "thanh trì", "lạng sơn", "cao bằng"],
        "desc": "Vỏ bánh mỏng mướt, nhân thịt băm mộc nhĩ thơm, ăn kèm chả quế và nước mắm ấm.",
        "ingredients": [
            "1 gói bột bánh cuốn", "200g thịt nạc vai xay, mộc nhĩ, hành tím",
            "150g chả quế, rau mùi, nước mắm pha chua ngọt",
        ],
        "steps": [
            "Pha bột bánh cuốn theo hướng dẫn trên bao bì, để nghỉ 30 phút.",
            "Xào chín thịt băm với mộc nhĩ băm nhỏ và hành tím.",
            "Tráng lớp bột mỏng trên chảo chống dính đậy vung 30 giây, cho nhân vào rồi cuộn lại, ăn kèm chả quế.",
        ],
    },
    {
        "name": "Mì Quảng Tôm Thịt",
        "search_kw": "Mì Quảng",
        "region": "Miền Trung",
        "type": "Món nước",
        "price": "40k - 60k",
        "emoji": "🍤",
        "tags": ["đà nẵng", "quảng nam", "hội an"],
        "desc": "Sợi mì vàng dai, nước lèo sền sệt đậm đà, ăn kèm bánh tráng nướng và đậu phộng rang.",
        "ingredients": [
            "300g sợi mì Quảng", "200g tôm tươi, 200g thịt ba chỉ",
            "Trứng cút, đậu phộng rang, bánh tráng nướng", "Hành tím, tỏi, nghệ bột, rau sống",
        ],
        "steps": [
            "Ướp tôm và thịt với nghệ, hành tỏi băm, nước mắm và tiêu.",
            "Phi thơm hành tím, xào săn thịt và tôm rồi đổ nước lọc xâm xấp, nêm đậm đà.",
            "Cho trứng cút luộc vào đun nhỏ lửa 10 phút. Xếp mì vào tô, chan nước lèo vừa đủ và rắc đậu phộng.",
        ],
    },
    {
        "name": "Bún Bò Huế",
        "search_kw": "Bún bò Huế",
        "region": "Miền Trung",
        "type": "Món nước",
        "price": "45k - 65k",
        "emoji": "🍲",
        "tags": ["huế", "đà nẵng", "quảng trị"],
        "desc": "Cay nồng hương sả và mắm ruốc, đầy ắp bắp bò, chả cua và giò heo.",
        "ingredients": [
            "500g bún sợi to", "300g bắp bò, 200g giò heo, chả cua",
            "Sả cây đập dập, mắm ruốc Huế, dầu điều", "Bắp chuối bào, giá đỗ, chanh, ớt",
        ],
        "steps": [
            "Hầm xương bò và giò heo cùng sả cây đập dập lấy nước ngọt.",
            "Hòa tan 2 thìa mắm ruốc với nước, lắng cặn rồi đổ phần nước trong vào nồi.",
            "Phi thơm sả băm với dầu điều tạo màu đỏ cam, cho vào nồi. Chan nước dùng lên bún và topping.",
        ],
    },
    {
        "name": "Bánh Bèo Chén & Bột Lọc",
        "search_kw": "Bánh bèo Huế",
        "region": "Miền Trung",
        "type": "Ăn vặt",
        "price": "30k - 50k",
        "emoji": "🍥",
        "tags": ["huế", "đà nẵng", "quảng bình"],
        "desc": "Bánh mềm mịn rắc tôm chấy đỏ au, da heo chiên giòn và mỡ hành béo ngậy.",
        "ingredients": [
            "200g bột gạo, 20g bột năng", "150g tôm tươi (làm tôm chấy)",
            "Hành lá, da heo chiên giòn, nước mắm ngọt",
        ],
        "steps": [
            "Pha bột gạo với nước và chút muối, đổ vào chén nhỏ hấp 7 phút.",
            "Tôm luộc chín, bóc vỏ, giã nhuyễn rồi rang khô trên chảo thành tôm chấy.",
            "Rắc tôm chấy, mỡ hành, da heo giòn lên mặt bánh, chan nước mắm ngọt ăn kèm.",
        ],
    },
    {
        "name": "Cơm Gà Hội An",
        "search_kw": "Cơm gà Hội An",
        "region": "Miền Trung",
        "type": "Món cơm",
        "price": "35k - 55k",
        "emoji": "🍗",
        "tags": ["hội an", "quảng nam", "đà nẵng", "phú yên"],
        "desc": "Cơm nấu bằng nước luộc gà vàng ươm, thịt gà xé trộn hành tây, rau răm chua ngọt.",
        "ingredients": [
            "1/2 con gà ta, 2 chén gạo", "Hành tây, rau răm, chanh, ớt, bột nghệ",
            "Gừng, hành tím, gia vị",
        ],
        "steps": [
            "Luộc gà cùng gừng và hành tím, vớt ra để nguội rồi xé phay.",
            "Vo gạo, trộn chút bột nghệ rồi nấu cơm bằng chính nước luộc gà.",
            "Trộn gà xé với hành tây thái mỏng, rau răm, nước cốt chanh và muối tiêu. Bày cạnh cơm vàng.",
        ],
    },
    {
        "name": "Bánh Xèo Miền Trung",
        "search_kw": "Bánh xèo miền Trung",
        "region": "Miền Trung",
        "type": "Món cơm",
        "price": "30k - 50k",
        "emoji": "🥞",
        "tags": ["đà nẵng", "bình định", "quy nhơn", "quảng ngãi"],
        "desc": "Vỏ bánh giòn rụm cỡ vừa ăn, nhân tôm thịt giá đỗ, cuốn bánh tráng chấm nước lèo đậu phộng.",
        "ingredients": [
            "1 gói bột bánh xèo, bột nghệ", "200g tôm, 200g thịt ba chỉ, giá đỗ, hành lá",
            "Bánh tráng, rau sống, nước mắm chua ngọt",
        ],
        "steps": [
            "Pha bột bánh xèo với nước, chút bột nghệ và hành lá thái nhỏ.",
            "Xào sơ tôm và thịt ba chỉ. Đổ dầu vào chảo nhỏ, múc 1 vá bột láng đều.",
            "Thêm tôm thịt và giá đỗ, đậy vung 2 phút rồi mở ra chiên đến khi viền bánh vàng giòn.",
        ],
    },
    {
        "name": "Nem Lụi Nướng Sả",
        "search_kw": "Nem lụi",
        "region": "Miền Trung",
        "type": "Món bún",
        "price": "35k - 60k",
        "emoji": "🍢",
        "tags": ["huế", "đà nẵng", "nha trang"],
        "desc": "Nem nướng thơm mùi sả và khói bếp, cuốn rau sống, xoài xanh chấm tương đậu béo bùi.",
        "ingredients": [
            "300g giò sống, 150g thịt xay, 10 cây sả", "Bánh tráng, rau sống, xoài xanh, dưa chuột",
            "Tương đậu phộng hoặc nước mắm chua ngọt",
        ],
        "steps": [
            "Trộn đều giò sống với thịt xay, tỏi băm, nước mắm và tiêu.",
            "Bọc hỗn hợp thịt quanh đầu cây sả, phết nhẹ lớp dầu ăn.",
            "Nướng nồi chiên không dầu ở 180°C trong 15 phút, trở mặt giữa chừng cho vàng đều.",
        ],
    },
    {
        "name": "Cơm Tấm Sườn Bì Chả",
        "search_kw": "Cơm tấm",
        "region": "Miền Nam",
        "type": "Món cơm",
        "price": "40k - 60k",
        "emoji": "🍛",
        "tags": ["sài gòn", "hcm", "hồ chí minh", "quận", "bình dương", "đồng nai"],
        "desc": "Sườn nướng mật ong mềm mọng, chả trứng béo ngậy, mỡ hành thơm nức mũi.",
        "ingredients": [
            "2 miếng sườn cốt lết", "2 chén gạo tấm", "Mật ong, dầu hào, sả băm, tỏi băm",
            "Hành lá (làm mỡ hành), đồ chua, nước mắm kẹo",
        ],
        "steps": [
            "Dần mềm sườn, ướp với dầu hào, mật ong, nước mắm, sả và tỏi băm ít nhất 1 tiếng.",
            "Nướng sườn bằng nồi chiên không dầu ở 180°C mỗi mặt 10 phút.",
            "Nấu cơm tấm hơi ráo. Đổ dầu nóng vào hành lá làm mỡ hành, bày ra đĩa ăn kèm nước mắm kẹo.",
        ],
    },
    {
        "name": "Hủ Tiếu Nam Vang",
        "search_kw": "Hủ tiếu Nam Vang",
        "region": "Miền Nam",
        "type": "Món nước",
        "price": "40k - 60k",
        "emoji": "🍜",
        "tags": ["sài gòn", "hcm", "hồ chí minh", "mỹ tho", "cần thơ"],
        "desc": "Nước dùng ngọt thanh từ xương và tôm khô, topping tôm, thịt bằm, trứng cút hấp dẫn.",
        "ingredients": [
            "300g hủ tiếu dai", "200g tôm tươi, 150g thịt bằm, trứng cút",
            "Xương ống hầm, củ cải trắng, tôm khô, hành tỏi phi", "Hẹ, giá đỗ, xà lách, cần tàu",
        ],
        "steps": [
            "Hầm xương ống cùng củ cải trắng và tôm khô 1 tiếng, vớt bọt để nước trong.",
            "Xào thơm tỏi với thịt bằm cho săn. Luộc chín tôm tươi và trứng cút.",
            "Trụng hủ tiếu, xếp topping và hành tỏi phi lên trên rồi chan nước dùng nóng hổi.",
        ],
    },
    {
        "name": "Bún Mắm Miền Tây",
        "search_kw": "Bún mắm",
        "region": "Miền Nam",
        "type": "Món nước",
        "price": "45k - 65k",
        "emoji": "🦑",
        "tags": ["cần thơ", "sóc trăng", "an giang", "miền tây", "sài gòn"],
        "desc": "Hương vị đậm đà khó quên với mắm cá linh, tôm, mực, heo quay và cà tím mềm ngọt.",
        "ingredients": [
            "100g mắm cá linh/cá sặc", "500g bún tươi, tôm, mực, thịt heo quay",
            "Cà tím, sả băm, ngải bún, rau đắng, bông súng",
        ],
        "steps": [
            "Nấu tan mắm với nước rồi lọc bỏ xương.",
            "Phi thơm sả băm, cho cà tím vào xào sơ rồi đổ nước mắm đã lọc vào nấu sôi.",
            "Cho tôm, mực vào trụng chín, bày bún, heo quay và chan nước dùng.",
        ],
    },
    {
        "name": "Bánh Canh Cua",
        "search_kw": "Bánh canh cua",
        "region": "Miền Nam",
        "type": "Món nước",
        "price": "45k - 70k",
        "emoji": "🦀",
        "tags": ["sài gòn", "hcm", "hồ chí minh", "vũng tàu"],
        "desc": "Nước dùng sánh mịn màu đỏ cam đẹp mắt, sợi bánh canh dai mềm đầy thịt cua và tôm.",
        "ingredients": [
            "300g sợi bánh canh bột lọc", "200g thịt cua, 150g tôm, trứng cút, chả cá",
            "Bột năng, dầu điều, hành ngò, tiêu",
        ],
        "steps": [
            "Hầm nước dùng gà/xương heo, cho dầu điều để tạo màu đẹp mắt.",
            "Hòa bột năng với nước rồi từ từ đổ vào nồi để tạo độ sánh vừa phải.",
            "Thả bánh canh, tôm, chả cá, thịt cua vào nấu sôi rồi múc ra tô, rắc tiêu và hành ngò.",
        ],
    },
    {
        "name": "Cơm Gà Xối Mỡ",
        "search_kw": "Cơm gà xối mỡ",
        "region": "Miền Nam",
        "type": "Món cơm",
        "price": "35k - 55k",
        "emoji": "🍗",
        "tags": ["sài gòn", "hcm", "hồ chí minh", "bình dương"],
        "desc": "Đùi gà chiên da giòn tan, thịt mềm mọng, ăn cùng cơm chiên đỏ cà chua và dưa leo.",
        "ingredients": [
            "2 đùi gà góc tư", "2 chén cơm nguội, tương cà, tỏi băm",
            "Dưa leo, cà chua, nước tương ớt",
        ],
        "steps": [
            "Luộc sơ đùi gà rồi để ráo, chiên ngập dầu (hoặc nồi chiên không dầu 200°C) cho da giòn rụm.",
            "Phi thơm tỏi, cho cơm nguội và tương cà vào đảo đều, nêm hạt nêm.",
            "Bày cơm, đùi gà chặt miếng ra đĩa, ăn kèm nước tương tỏi ớt.",
        ],
    },
    {
        "name": "Gỏi Cuốn Tôm Thịt",
        "search_kw": "Gỏi cuốn tôm thịt",
        "region": "Miền Nam",
        "type": "Món bún",
        "price": "30k - 45k",
        "emoji": "🌯",
        "tags": ["sài gòn", "hcm", "hồ chí minh", "tây ninh"],
        "desc": "Thanh mát, nhẹ bụng với tôm luộc, thịt ba chỉ, bún tươi và rau thơm chấm tương đậu.",
        "ingredients": [
            "1 xấp bánh tráng", "200g tôm tươi, 200g thịt ba chỉ, bún tươi",
            "Xà lách, hẹ, rau thơm, tương đen, đậu phộng giã",
        ],
        "steps": [
            "Luộc chín tôm và thịt ba chỉ, tôm bóc vỏ bổ đôi, thịt thái lát mỏng.",
            "Nhúng nhanh bánh tráng qua nước, xếp xà lách, rau thơm, bún, thịt và tôm rồi cuộn chặt tay.",
            "Pha tương đen với chút bơ đậu phộng, nước ấm, rắc đậu phộng giã lên trên để chấm.",
        ],
    },
    {
        "name": "Bánh Tráng Trộn & Trà Tắc",
        "search_kw": "Bánh tráng trộn",
        "region": "Miền Nam",
        "type": "Ăn vặt",
        "price": "20k - 35k",
        "emoji": "🧋",
        "tags": ["sài gòn", "hcm", "tây ninh", "hồ chí minh"],
        "desc": "Chua cay mặn ngọt đủ vị, nhâm nhi buổi chiều cùng ly trà tắc mát lạnh.",
        "ingredients": [
            "100g bánh tráng cắt sợi", "Xoài xanh bào sợi, trứng cút luộc, bò khô",
            "Sa tế, muối tôm Tây Ninh, dầu điều, tắc (quất)", "Hành phi, rau răm, đậu phộng rang",
        ],
        "steps": [
            "Cho bánh tráng vào tô, thêm muối tôm, sa tế, dầu điều và vắt nước tắc trộn đều.",
            "Thêm xoài xanh, rau răm, bò khô, trứng cút, hành phi và đậu phộng trộn nhẹ rồi ăn ngay.",
        ],
    },
    {
        "name": "Bánh Tráng Nướng Đà Lạt",
        "search_kw": "Bánh tráng nướng",
        "region": "Miền Trung",
        "type": "Ăn vặt",
        "price": "15k - 30k",
        "emoji": "🍕",
        "tags": ["đà lạt", "lâm đồng", "phan thiết"],
        "desc": "Pizza Việt Nam giòn rụm với trứng gà, hành lá, xúc xích, tép khô và phô mai.",
        "ingredients": [
            "2 cái bánh tráng mỏng", "2 quả trứng gà, xúc xích, hành lá, tép khô, phô mai",
            "Tương ớt, mayonnaise",
        ],
        "steps": [
            "Đặt bánh tráng lên chảo nóng lửa nhỏ, đập trứng và phết đều hành lá lên mặt bánh.",
            "Rắc xúc xích, tép khô, phô mai lên trên, nướng đến khi đế bánh giòn thì xịt tương ớt và gập đôi.",
        ],
    },
    {
        "name": "Chân Gà Sốt Thái",
        "search_kw": "Chân gà sốt Thái",
        "region": "Miền Nam",
        "type": "Ăn vặt",
        "price": "35k - 60k",
        "emoji": "🌶️",
        "tags": ["sài gòn", "hcm", "hà nội", "đà nẵng"],
        "desc": "Chân gà rút xương giòn sần sật, thấm đẫm sốt tắc sả ớt chua cay ăn kèm xoài non.",
        "ingredients": [
            "400g chân gà rút xương", "1 quả xoài xanh, cóc non, sả cây, tắc",
            "Nước mắm, đường, tương ớt, ớt bột Hàn Quốc",
        ],
        "steps": [
            "Luộc chân gà với sả gừng rồi ngâm nước đá 15 phút cho giòn.",
            "Nấu sôi hỗn hợp nước mắm, đường, tương ớt và ớt bột cho sệt lại rồi để nguội.",
            "Trộn đều chân gà, sả tắc thái lát, xoài non với sốt, để tủ lạnh 1 tiếng cho thấm.",
        ],
    },
    {
        "name": "Bánh Mì Chảo",
        "search_kw": "Bánh mì chảo",
        "region": "Miền Bắc",
        "type": "Món cơm",
        "price": "30k - 50k",
        "emoji": "🍳",
        "tags": ["hà nội", "cầu giấy", "hải phòng"],
        "desc": "Chảo gang nóng hổi gồm pate, trứng ốp la, xúc xích, khoai tây nghiền và sốt cà chua béo ngậy.",
        "ingredients": [
            "2 ổ bánh mì giòn", "2 quả trứng gà, 2 thìa pate, xúc xích",
            "Cà chua, tương ớt, bơ lạt",
        ],
        "steps": [
            "Làm sốt cà chua từ cà chua băm nhỏ, tương ớt, chút đường và bơ.",
            "Đặt chảo gang lên bếp, cho pate, xúc xích, trứng ốp la vào chiên vừa chín.",
            "Chan sốt cà chua nóng quanh chảo, rắc hành ngò và chấm bánh mì nóng giòn.",
        ],
    },
    {
        "name": "Tào Phớ Trân Châu Đường Đen",
        "search_kw": "Tào phớ trân châu",
        "region": "Miền Bắc",
        "type": "Ăn vặt",
        "price": "15k - 30k",
        "emoji": "🍮",
        "tags": ["hà nội", "cầu giấy", "đống đa"],
        "desc": "Mềm mịn tan ngay trong miệng, mát lạnh ngọt thanh cùng trân châu dai dẻo và nước cốt dừa.",
        "ingredients": [
            "500ml sữa đậu nành, 5g bột gelatin", "Trân châu đen, đường đen, nước cốt dừa",
        ],
        "steps": [
            "Hòa gelatin với sữa đậu nành ấm, đổ ra bát để ngăn mát 3 tiếng cho đông.",
            "Nấu sôi đường đen với trân châu luộc sẵn để tạo sốt sánh.",
            "Hớt tào phớ ra bát, thêm trân châu đường đen, nước cốt dừa và đá viên.",
        ],
    },
    {
        "name": "Gà Rán & Khoai Tây Chiên",
        "search_kw": "Gà rán",
        "region": "Quốc tế / Phổ biến",
        "type": "Ăn vặt",
        "price": "35k - 70k",
        "emoji": "🍟",
        "tags": [],
        "desc": "Gà tẩm bột giòn tan bên ngoài, mọng nước bên trong, nhâm nhi cùng khoai tây chiên giòn.",
        "ingredients": [
            "400g cánh/đùi gà", "1 gói bột chiên giòn, 200g khoai tây cắt thanh",
            "Tương ớt, tương cà",
        ],
        "steps": [
            "Ướp gà với chút muối tiêu 20 phút, lăn qua lớp bột chiên giòn khô.",
            "Chiên gà ngập dầu lửa vừa đến khi vàng giòn (hoặc nồi chiên không dầu 190°C trong 20 phút).",
            "Chiên giòn khoai tây và thưởng thức cùng tương ớt/tương cà.",
        ],
    },
]

# --- 76 MÓN MỞ RỘNG (TỔNG = 100 MÓN, PHÂN LOẠI CHUẨN VÙNG MIỀN) ---
EXTRA_SPECS = [
    # Miền Bắc (12)
    ("Phở Gà Ta", "Phở gà", "Miền Bắc", "Món nước", "40k - 60k", "🍗", ["hà nội", "cầu giấy"]),
    ("Bún Thang Hà Nội", "Bún thang", "Miền Bắc", "Món bún", "45k - 70k", "🍲", ["hà nội", "hoàn kiếm"]),
    ("Chả Cá Lã Vọng", "Chả cá Lã Vọng", "Miền Bắc", "Món bún", "65k - 120k", "🐟", ["hà nội", "hoàn kiếm"]),
    ("Bánh Đa Cua Hải Phòng", "Bánh đa cua", "Miền Bắc", "Món nước", "35k - 55k", "🦀", ["hải phòng"]),
    ("Miến Lươn Nghệ An", "Miến lươn", "Miền Trung", "Món nước", "40k - 65k", "🍜", ["nghệ an", "vinh", "hà nội"]),
    ("Bún Cá Cay Hải Phòng", "Bún cá cay", "Miền Bắc", "Món bún", "35k - 55k", "🐠", ["hải phòng"]),
    ("Xôi Lạc Chả Lụa", "Xôi lạc", "Miền Bắc", "Món cơm", "20k - 35k", "🥜", ["hà nội", "vĩnh phúc"]),
    ("Bánh Mì Pate Trứng", "Bánh mì pate", "Miền Bắc", "Ăn vặt", "20k - 35k", "🥖", ["hà nội", "hải phòng"]),
    ("Bún Mọc Sườn Chua", "Bún mọc", "Miền Bắc", "Món bún", "35k - 55k", "🍖", ["hà nội", "cầu giấy"]),
    ("Cơm Rang Dưa Bò", "Cơm rang dưa bò", "Miền Bắc", "Món cơm", "40k - 65k", "🍛", ["hà nội", "cầu giấy"]),
    ("Nem Chua Rán", "Nem chua rán", "Miền Bắc", "Ăn vặt", "25k - 50k", "🍢", ["hà nội", "hoàn kiếm"]),
    ("Phở Cuốn Ngũ Xã", "Phở cuốn", "Miền Bắc", "Ăn vặt", "35k - 60k", "🌯", ["hà nội", "ba đình"]),
    # Miền Trung (12)
    ("Cao Lầu Hội An", "Cao lầu", "Miền Trung", "Món nước", "40k - 65k", "🍜", ["hội an", "quảng nam"]),
    ("Bún Chả Cá Nha Trang", "Bún chả cá", "Miền Trung", "Món bún", "35k - 55k", "🐟", ["nha trang", "khánh hòa", "đà nẵng"]),
    ("Cơm Hến Huế", "Cơm hến", "Miền Trung", "Món cơm", "25k - 45k", "🐚", ["huế"]),
    ("Bánh Căn Phan Thiết", "Bánh căn", "Miền Trung", "Ăn vặt", "25k - 45k", "🥞", ["phan thiết", "bình thuận", "đà lạt"]),
    ("Bánh Tráng Cuốn Thịt Heo", "Bánh tráng thịt heo", "Miền Trung", "Món bún", "55k - 95k", "🥩", ["đà nẵng"]),
    ("Bún Nghệ Đà Nẵng", "Bún nghệ", "Miền Trung", "Món bún", "35k - 55k", "💛", ["đà nẵng"]),
    ("Gỏi Cá Trích", "Gỏi cá trích", "Miền Nam", "Ăn vặt", "60k - 110k", "🥗", ["phú quốc", "kiên giang"]),
    ("Bánh Đập", "Bánh đập", "Miền Trung", "Ăn vặt", "20k - 35k", "🍘", ["quảng nam", "hội an", "đà nẵng"]),
    ("Bún Sứa Nha Trang", "Bún sứa", "Miền Trung", "Món nước", "35k - 55k", "🪼", ["nha trang", "khánh hòa"]),
    ("Cơm Niêu Đất", "Cơm niêu", "Miền Trung", "Món cơm", "50k - 90k", "🍲", ["đà lạt", "huế", "đà nẵng"]),
    ("Ram Bắp Quảng Ngãi", "Ram bắp", "Miền Trung", "Ăn vặt", "25k - 45k", "🌽", ["quảng ngãi", "đà nẵng"]),
    ("Bánh Khọt Vũng Tàu", "Bánh khọt", "Miền Nam", "Ăn vặt", "35k - 65k", "🍤", ["vũng tàu", "sài gòn"]),
    # Miền Nam (12)
    ("Phá Lấu Bò", "Phá lấu bò", "Miền Nam", "Món nước", "30k - 55k", "🥘", ["sài gòn", "hcm", "hồ chí minh"]),
    ("Hủ Tiếu Gõ", "Hủ tiếu gõ", "Miền Nam", "Món nước", "25k - 45k", "🍜", ["sài gòn", "hcm", "hồ chí minh"]),
    ("Cơm Chiên Dương Châu", "Cơm chiên Dương Châu", "Miền Nam", "Món cơm", "35k - 60k", "🍛", ["sài gòn", "hcm"]),
    ("Bò Kho Bánh Mì", "Bò kho", "Miền Nam", "Món nước", "40k - 65k", "🥩", ["sài gòn", "hcm", "hồ chí minh"]),
    ("Bánh Mì Thịt Nướng", "Bánh mì thịt nướng", "Miền Nam", "Ăn vặt", "20k - 38k", "🥖", ["sài gòn", "hcm"]),
    ("Lẩu Gà Lá É", "Lẩu gà lá é", "Miền Trung", "Món nước", "120k - 220k", "🍲", ["đà lạt", "phú yên"]),
    ("Cơm Tấm Ba Rọi Nướng", "Cơm tấm ba rọi", "Miền Nam", "Món cơm", "40k - 65k", "🍖", ["sài gòn", "hcm", "hồ chí minh"]),
    ("Bún Thịt Nướng Chả Giò", "Bún thịt nướng", "Miền Nam", "Món bún", "35k - 58k", "🥗", ["sài gòn", "hcm", "cần thơ"]),
    ("Bánh Xèo Miền Tây", "Bánh xèo miền Tây", "Miền Nam", "Món cơm", "40k - 75k", "🥞", ["cần thơ", "miền tây", "sài gòn"]),
    ("Cháo Lòng", "Cháo lòng", "Miền Bắc", "Món nước", "30k - 55k", "🥣", ["hà nội", "vĩnh phúc"]),
    ("Cơm Chay Thập Cẩm", "Cơm chay", "Miền Nam", "Món cơm", "30k - 50k", "🥬", ["sài gòn", "huế"]),
    ("Bánh Flan Nước Cốt Dừa", "Bánh flan", "Miền Nam", "Ăn vặt", "15k - 30k", "🍮", ["sài gòn", "đà lạt"]),
    # Ăn vặt (20)
    ("Takoyaki Bạch Tuộc", "Takoyaki", "Quốc tế / Phổ biến", "Ăn vặt", "30k - 55k", "🐙", []),
    ("Tokbokki Phô Mai", "Tokbokki", "Quốc tế / Phổ biến", "Ăn vặt", "35k - 65k", "🌶️", []),
    ("Bánh Mì Que Hải Phòng", "Bánh mì que", "Miền Bắc", "Ăn vặt", "10k - 25k", "🥖", ["hải phòng", "hà nội"]),
    ("Khoai Lang Lắc Xí Muội", "Khoai lang lắc", "Quốc tế / Phổ biến", "Ăn vặt", "20k - 35k", "🍠", []),
    ("Cá Viên Chiên Mắm Tỏi", "Cá viên chiên", "Miền Nam", "Ăn vặt", "25k - 50k", "🍢", ["sài gòn", "hcm"]),
    ("Bắp Xào Bơ Tỏi", "Bắp xào", "Miền Nam", "Ăn vặt", "20k - 35k", "🌽", ["sài gòn", "đà lạt"]),
    ("Há Cảo Xíu Mại", "Há cảo", "Quốc tế / Phổ biến", "Ăn vặt", "30k - 55k", "🥟", ["sài gòn", "hà nội"]),
    ("Bánh Giò Nóng", "Bánh giò", "Miền Bắc", "Ăn vặt", "20k - 35k", "🍙", ["hà nội", "cầu giấy", "vĩnh phúc"]),
    ("Bánh Bao Nhân Thịt Trứng", "Bánh bao", "Quốc tế / Phổ biến", "Ăn vặt", "18k - 35k", "🥟", []),
    ("Xúc Xích Đức Nướng", "Xúc xích nướng", "Quốc tế / Phổ biến", "Ăn vặt", "20k - 40k", "🌭", []),
    ("Mì Cay Hàn Quốc", "Mì cay", "Quốc tế / Phổ biến", "Món nước", "40k - 65k", "🔥", []),
    ("Gà Sốt Phô Mai", "Gà sốt phô mai", "Quốc tế / Phổ biến", "Ăn vặt", "55k - 95k", "🧀", []),
    ("Bánh Tráng Cuộn Bơ", "Bánh tráng cuộn bơ", "Miền Nam", "Ăn vặt", "20k - 35k", "🥑", ["sài gòn", "tây ninh"]),
    ("Rau Câu Dừa", "Rau câu dừa", "Miền Nam", "Ăn vặt", "15k - 30k", "🥥", ["bến tre", "cần thơ", "sài gòn"]),
    ("Chè Khúc Bạch", "Chè khúc bạch", "Miền Nam", "Ăn vặt", "25k - 45k", "🍨", ["sài gòn", "hà nội"]),
    ("Chè Thái Sầu Riêng", "Chè Thái", "Miền Trung", "Ăn vặt", "25k - 45k", "🍧", ["đà nẵng", "sài gòn"]),
    ("Kem Cuộn Thái Lan", "Kem cuộn", "Quốc tế / Phổ biến", "Ăn vặt", "25k - 45k", "🍦", []),
    ("Bánh Crepe Sầu Riêng", "Bánh crepe", "Quốc tế / Phổ biến", "Ăn vặt", "20k - 40k", "🥞", []),
    ("Nui Xào Bò", "Nui xào bò", "Miền Nam", "Món cơm", "35k - 55k", "🍝", ["sài gòn", "hcm"]),
    ("Mì Ý Sốt Bò Bằm", "Mì Ý", "Quốc tế / Phổ biến", "Món bún", "45k - 80k", "🍝", []),
    # Đồ uống & Quốc tế (20)
    ("Trà Sữa Trân Châu Đường Đen", "Trà sữa trân châu", "Quốc tế / Phổ biến", "Đồ uống", "25k - 55k", "🧋", []),
    ("Trà Đào Cam Sả", "Trà đào cam sả", "Quốc tế / Phổ biến", "Đồ uống", "25k - 50k", "🍑", []),
    ("Cà Phê Muối", "Cà phê muối", "Miền Trung", "Đồ uống", "25k - 45k", "☕", ["huế", "đà nẵng"]),
    ("Bạc Xỉu Đá", "Bạc xỉu", "Miền Nam", "Đồ uống", "22k - 42k", "🥛", ["sài gòn", "hcm"]),
    ("Sinh Tố Bơ", "Sinh tố bơ", "Miền Trung", "Đồ uống", "25k - 45k", "🥑", ["đà lạt", "sài gòn"]),
    ("Nước Mía Trân Châu Cốt Dừa", "Nước mía", "Miền Nam", "Đồ uống", "15k - 30k", "🥤", ["sài gòn", "cần thơ"]),
    ("Trà Chanh Giã Tay", "Trà chanh giã tay", "Miền Bắc", "Đồ uống", "20k - 38k", "🍋", ["hà nội", "cầu giấy"]),
    ("Matcha Latte", "Matcha latte", "Quốc tế / Phổ biến", "Đồ uống", "35k - 65k", "🍵", []),
    ("Ramen Tonkotsu", "Ramen", "Quốc tế / Phổ biến", "Món nước", "75k - 140k", "🍜", []),
    ("Sushi Cá Hồi", "Sushi", "Quốc tế / Phổ biến", "Món cơm", "80k - 180k", "🍣", []),
    ("Cơm Cà Ri Nhật", "Cơm cà ri Nhật", "Quốc tế / Phổ biến", "Món cơm", "65k - 120k", "🍛", []),
    ("Pad Thái Tôm", "Pad Thái", "Quốc tế / Phổ biến", "Món bún", "55k - 95k", "🍤", []),
    ("Bibimbap Hàn Quốc", "Bibimbap", "Quốc tế / Phổ biến", "Món cơm", "65k - 115k", "🍚", []),
    ("Pizza Hải Sản", "Pizza", "Quốc tế / Phổ biến", "Ăn vặt", "85k - 190k", "🍕", []),
    ("Burger Bò Phô Mai", "Burger bò", "Quốc tế / Phổ biến", "Ăn vặt", "45k - 85k", "🍔", []),
    ("Cơm Trộn Gà Teriyaki", "Cơm gà Teriyaki", "Quốc tế / Phổ biến", "Món cơm", "55k - 95k", "🍗", []),
    ("Miến Trộn Hàn Quốc", "Miến trộn Hàn Quốc", "Quốc tế / Phổ biến", "Món bún", "45k - 80k", "🥢", []),
    ("Súp Cua Óc Heo", "Súp cua", "Miền Nam", "Món nước", "25k - 45k", "🥣", ["sài gòn", "hcm"]),
    ("Cháo Sườn Quẩy", "Cháo sườn", "Miền Bắc", "Món nước", "25k - 45k", "🥣", ["hà nội", "hoàn kiếm", "cầu giấy"]),
    ("Bún Chả Cá Thu", "Bún chả cá thu", "Miền Trung", "Món bún", "38k - 60k", "🐟", ["nha trang", "quy nhơn", "bình định"]),
]

TEMPLATE_RECIPES = {
    "Món nước": (
        ["300g nguyên liệu chính", "Sợi/bún/mì tùy chọn", "Hành tím, gừng, hành lá, rau thơm", "Gia vị cơ bản"],
        [
            "Sơ chế nguyên liệu chính và chần sơ qua nước sôi để khử mùi.",
            "Ninh nước dùng với hành, gừng và nêm nếm vừa ăn.",
            "Trụng sợi/bún/mì, xếp topping lên tô rồi chan nước dùng nóng hổi.",
        ],
    ),
    "Món bún": (
        ["300g nguyên liệu chính", "400g bún/miến/mì", "Rau sống, dưa leo, giá đỗ", "Nước mắm hoặc sốt chấm"],
        [
            "Sơ chế và tẩm ướp nguyên liệu chính, sau đó chế biến chín vàng/thơm.",
            "Pha nước chấm hoặc sốt trộn chua ngọt vừa miệng.",
            "Xếp bún, rau và topping ra tô/đĩa, chan nước chấm và trộn đều.",
        ],
    ),
    "Món cơm": (
        ["2 chén cơm", "250g thịt/hải sản/đậu", "Hành tỏi, dầu ăn, rau ăn kèm", "Gia vị nêm nếm"],
        [
            "Tẩm ướp nguyên liệu chính rồi áp chảo, nướng hoặc xào chín.",
            "Chuẩn bị cơm nóng/tơi hạt và rau ăn kèm.",
            "Bày món chính cùng cơm, rưới thêm sốt hoặc mỡ hành nếu thích.",
        ],
    ),
    "Ăn vặt": (
        ["250g nguyên liệu chính", "Bột chiên/sốt/topping ăn kèm", "Dầu ăn hoặc nồi chiên không dầu", "Tương ớt, mayonnaise"],
        [
            "Sơ chế nguyên liệu, trộn gia vị hoặc tẩm bột đều tay.",
            "Chiên/nướng/hấp đến khi chín vàng giòn.",
            "Dọn ra đĩa kèm sốt chấm và thưởng thức ngay khi còn nóng.",
        ],
    ),
    "Đồ uống": (
        ["Nguyên liệu pha chế chính", "Sữa/trà/nước cốt trái cây", "Đường/mật ong, đá viên", "Topping (trân châu, kem, lát trái cây)"],
        [
            "Ủ trà hoặc pha cốt nền theo khẩu vị, để nguội bớt.",
            "Chuẩn bị topping và đá viên vào ly.",
            "Rót phần nền lên trên, khuấy nhẹ và thưởng thức mát lạnh.",
        ],
    ),
}
PROVINCE_FOODS = [
    # ===== MIỀN BẮC =====
    # Hà Giang
    ("Cháo Ấu Tẩu", "Cháo ấu tẩu Hà Giang", "Miền Bắc", "Món nước", "35k - 55k", "🥣", ["hà giang"]),
    ("Thắng Cố Hà Giang", "Thắng cố Hà Giang", "Miền Bắc", "Món nước", "60k - 120k", "🍲", ["hà giang", "đồng văn"]),
    ("Bánh Tam Giác Mạch", "Bánh tam giác mạch", "Miền Bắc", "Ăn vặt", "15k - 30k", "🍪", ["hà giang"]),
    # Cao Bằng
    ("Phở Chua Cao Bằng", "Phở chua Cao Bằng", "Miền Bắc", "Món bún", "35k - 50k", "🍜", ["cao bằng"]),
    ("Bánh Áp Chao", "Bánh áp chao Cao Bằng", "Miền Bắc", "Ăn vặt", "15k - 30k", "🥟", ["cao bằng"]),
    ("Vịt Quay 7 Vị", "Vịt quay 7 vị Cao Bằng", "Miền Bắc", "Món cơm", "150k - 250k", "🦆", ["cao bằng"]),
    # Bắc Kạn
    ("Miến Dong Na Rì", "Miến dong Na Rì", "Miền Bắc", "Món nước", "30k - 45k", "🍜", ["bắc kạn"]),
    ("Bánh Coóc Mò", "Bánh coóc mò", "Miền Bắc", "Ăn vặt", "15k - 30k", "🍙", ["bắc kạn"]),
    # Tuyên Quang
    ("Bánh Gai Chiêm Hóa", "Bánh gai Chiêm Hóa", "Miền Bắc", "Ăn vặt", "15k - 30k", "🍘", ["tuyên quang"]),
    ("Cơm Lam Tuyên Quang", "Cơm lam Tuyên Quang", "Miền Bắc", "Món cơm", "25k - 45k", "🍚", ["tuyên quang"]),
    # Lào Cai
    ("Lẩu Cá Hồi Sa Pa", "Lẩu cá hồi Sa Pa", "Miền Bắc", "Món nước", "250k - 450k", "🍲", ["lào cai", "sa pa", "sapa"]),
    ("Thắng Cố Sa Pa", "Thắng cố Sa Pa", "Miền Bắc", "Món nước", "80k - 150k", "🥘", ["lào cai", "sa pa", "sapa"]),
    ("Đồ Nướng Sa Pa", "Đồ nướng Sa Pa", "Miền Bắc", "Ăn vặt", "40k - 100k", "🍢", ["lào cai", "sa pa", "sapa"]),
    # Điện Biên
    ("Xôi Nếp Nương Điện Biên", "Xôi nếp nương Điện Biên", "Miền Bắc", "Món cơm", "25k - 45k", "🍚", ["điện biên"]),
    ("Gà Nướng Mắc Khén", "Gà nướng mắc khén", "Miền Bắc", "Món cơm", "150k - 280k", "🍗", ["điện biên", "sơn la", "lai châu"]),
    # Lai Châu
    ("Lợn Cắp Nách Nướng", "Lợn cắp nách Lai Châu", "Miền Bắc", "Món cơm", "120k - 250k", "🥩", ["lai châu"]),
    ("Pa Pỉnh Tộp", "Pa pỉnh tộp", "Miền Bắc", "Món cơm", "100k - 200k", "🐟", ["lai châu", "điện biên", "sơn la"]),
    # Sơn La
    ("Bê Chao Mộc Châu", "Bê chao Mộc Châu", "Miền Bắc", "Món cơm", "100k - 180k", "🥩", ["sơn la", "mộc châu"]),
    ("Cá Suối Nướng Mộc Châu", "Cá suối nướng Mộc Châu", "Miền Bắc", "Món cơm", "80k - 150k", "🐟", ["sơn la", "mộc châu"]),
    # Yên Bái
    ("Xôi Ngũ Sắc Tú Lệ", "Xôi ngũ sắc", "Miền Bắc", "Món cơm", "25k - 45k", "🍚", ["yên bái", "tú lệ", "mù cang chải"]),
    ("Cốm Tú Lệ", "Cốm Tú Lệ", "Miền Bắc", "Ăn vặt", "30k - 60k", "🌾", ["yên bái", "tú lệ"]),
    # Hòa Bình
    ("Cơm Lam Hòa Bình", "Cơm lam Hòa Bình", "Miền Bắc", "Món cơm", "20k - 40k", "🍚", ["hòa bình", "mai châu"]),
    ("Lợn Mán Thui Luộc", "Lợn mán Hòa Bình", "Miền Bắc", "Món cơm", "120k - 220k", "🍖", ["hòa bình", "mai châu"]),
    # Thái Nguyên
    ("Bánh Chưng Bờ Đậu", "Bánh chưng Bờ Đậu", "Miền Bắc", "Món cơm", "30k - 60k", "🍙", ["thái nguyên"]),
    ("Trám Đen Nhồi Thịt", "Trám đen Thái Nguyên", "Miền Bắc", "Món cơm", "50k - 90k", "🥘", ["thái nguyên"]),
    # Lạng Sơn
    ("Phở Chua Lạng Sơn", "Phở chua Lạng Sơn", "Miền Bắc", "Món bún", "35k - 55k", "🍜", ["lạng sơn"]),
    ("Vịt Quay Lạng Sơn", "Vịt quay Lạng Sơn", "Miền Bắc", "Món cơm", "160k - 260k", "🦆", ["lạng sơn"]),
    ("Khâu Nhục Lạng Sơn", "Khâu nhục Lạng Sơn", "Miền Bắc", "Món cơm", "80k - 140k", "🍖", ["lạng sơn"]),
    # Quảng Ninh
    ("Bún Bề Bề Hạ Long", "Bún bề bề Hạ Long", "Miền Bắc", "Món nước", "45k - 70k", "🦐", ["quảng ninh", "hạ long"]),
    ("Chả Mực Hạ Long", "Chả mực Hạ Long", "Miền Bắc", "Ăn vặt", "60k - 120k", "🦑", ["quảng ninh", "hạ long"]),
    ("Sữa Chua Trân Châu Hạ Long", "Sữa chua trân châu Hạ Long", "Miền Bắc", "Đồ uống", "25k - 45k", "🍨", ["quảng ninh", "hạ long"]),
    # Bắc Giang
    ("Bánh Đa Kế", "Bánh đa Kế", "Miền Bắc", "Ăn vặt", "15k - 30k", "🍘", ["bắc giang"]),
    ("Mì Chũ", "Mì Chũ Bắc Giang", "Miền Bắc", "Món nước", "30k - 50k", "🍜", ["bắc giang"]),
    # Phú Thọ
    ("Thịt Chua Thanh Sơn", "Thịt chua Thanh Sơn", "Miền Bắc", "Ăn vặt", "40k - 80k", "🥩", ["phú thọ"]),
    ("Bánh Tai Phú Thọ", "Bánh tai Phú Thọ", "Miền Bắc", "Ăn vặt", "15k - 30k", "🥟", ["phú thọ"]),
    # Vĩnh Phúc
    ("Ngọn Su Su Xào Tỏi", "Su su Tam Đảo", "Miền Bắc", "Món cơm", "35k - 60k", "🥬", ["vĩnh phúc", "tam đảo", "vĩnh yên"]),
    ("Gà Đồi Tam Đảo Nướng", "Gà đồi Tam Đảo", "Miền Bắc", "Món cơm", "180k - 320k", "🍗", ["vĩnh phúc", "tam đảo", "vĩnh yên"]),
    ("Bánh Ngõa Lũng Ngoại", "Bánh ngõa Vĩnh Phúc", "Miền Bắc", "Ăn vặt", "20k - 40k", "🍪", ["vĩnh phúc"]),
    # Bắc Ninh
    ("Bánh Phu Thê Đình Bảng", "Bánh phu thê Bắc Ninh", "Miền Bắc", "Ăn vặt", "20k - 40k", "🍘", ["bắc ninh"]),
    ("Bánh Khúc Làng Diềm", "Bánh khúc Bắc Ninh", "Miền Bắc", "Ăn vặt", "15k - 30k", "🍙", ["bắc ninh"]),
    ("Nem Bùi Ninh Xá", "Nem Bùi Bắc Ninh", "Miền Bắc", "Ăn vặt", "30k - 50k", "🍢", ["bắc ninh"]),
    # Hải Dương
    ("Bánh Đậu Xanh Hải Dương", "Bánh đậu xanh", "Miền Bắc", "Ăn vặt", "25k - 50k", "🟨", ["hải dương"]),
    ("Bún Cá Rô Đồng Hải Dương", "Bún cá rô đồng Hải Dương", "Miền Bắc", "Món bún", "35k - 50k", "🐟", ["hải dương"]),
    # Hưng Yên
    ("Bún Thang Lươn Hưng Yên", "Bún thang lươn Phố Hiến", "Miền Bắc", "Món bún", "40k - 60k", "🍲", ["hưng yên"]),
    ("Chè Sen Long Nhãn", "Chè sen long nhãn", "Miền Bắc", "Đồ uống", "25k - 45k", "🍨", ["hưng yên"]),
    # Thái Bình
    ("Bún Cá Quỳnh Côi", "Bún cá Quỳnh Côi", "Miền Bắc", "Món bún", "30k - 50k", "🐟", ["thái bình"]),
    ("Bánh Cáy Thái Bình", "Bánh cáy", "Miền Bắc", "Ăn vặt", "25k - 45k", "🍪", ["thái bình"]),
    # Hà Nam
    ("Bún Cá Rô Đồng Hà Nam", "Bún cá rô đồng Phủ Lý", "Miền Bắc", "Món bún", "30k - 45k", "🐟", ["hà nam", "phủ lý"]),
    ("Bánh Cuốn Phủ Lý", "Bánh cuốn Phủ Lý", "Miền Bắc", "Món bún", "30k - 45k", "🥟", ["hà nam", "phủ lý"]),
    # Nam Định
    ("Phở Bò Nam Định", "Phở bò Nam Định", "Miền Bắc", "Món nước", "35k - 55k", "🍜", ["nam định"]),
    ("Bún Đũa Nam Định", "Bún đũa Nam Định", "Miền Bắc", "Món nước", "30k - 45k", "🍜", ["nam định"]),
    ("Xôi Xíu Nam Định", "Xôi xíu Nam Định", "Miền Bắc", "Món cơm", "25k - 40k", "🍚", ["nam định"]),
    # Ninh Bình
    ("Cơm Cháy Thịt Dê", "Cơm cháy thịt dê", "Miền Bắc", "Món cơm", "60k - 120k", "🐐", ["ninh bình", "hoa lư", "tràng an"]),
    ("Dê Núi Nướng Tảng", "Dê núi Ninh Bình", "Miền Bắc", "Món cơm", "120k - 250k", "🥩", ["ninh bình", "hoa lư"]),
    ("Bún Mọc Kim Sơn", "Bún mọc Kim Sơn", "Miền Bắc", "Món bún", "30k - 45k", "🍜", ["ninh bình", "kim sơn"]),
    ("Ốc Núi Ninh Bình", "Ốc núi Ninh Bình", "Miền Bắc", "Ăn vặt", "50k - 90k", "🐚", ["ninh bình", "tam điệp"]),
    ("Gỏi Cá Nhệch Kim Sơn", "Gỏi cá nhệch", "Miền Bắc", "Ăn vặt", "80k - 150k", "🐟", ["ninh bình", "kim sơn"]),

    # ===== MIỀN TRUNG & TÂY NGUYÊN =====
    # Thanh Hóa
    ("Nem Chua Thanh Hóa", "Nem chua Thanh Hóa", "Miền Trung", "Ăn vặt", "30k - 50k", "🍢", ["thanh hóa"]),
    ("Bánh Tôm Bà Đen / Bánh Khoái", "Bánh khoái Thanh Hóa", "Miền Trung", "Ăn vặt", "25k - 45k", "🥞", ["thanh hóa"]),
    ("Cháo Lươn Thanh Hóa", "Cháo lươn Thanh Hóa", "Miền Trung", "Món nước", "30k - 50k", "🥣", ["thanh hóa"]),
    # Nghệ An
    ("Cháo Lươn Nghệ An", "Cháo lươn Nghệ An", "Miền Trung", "Món nước", "35k - 55k", "🥣", ["nghệ an", "vinh"]),
    ("Súp Lươn Bánh Mì", "Súp lươn Vinh", "Miền Trung", "Món nước", "35k - 55k", "🍜", ["nghệ an", "vinh"]),
    # Hà Tĩnh
    ("Bánh Mướt Ram Giò", "Bánh mướt ram giò", "Miền Trung", "Món bún", "25k - 45k", "🥟", ["hà tĩnh"]),
    ("Kẹo Cu Đơ", "Kẹo cu đơ Hà Tĩnh", "Miền Trung", "Ăn vặt", "25k - 50k", "🍪", ["hà tĩnh"]),
    # Quảng Bình
    ("Cháo Canh Quảng Bình", "Cháo canh Quảng Bình", "Miền Trung", "Món nước", "30k - 45k", "🍜", ["quảng bình", "đồng hới"]),
    ("Bánh Bột Lọc Quảng Bình", "Bánh bột lọc Quảng Bình", "Miền Trung", "Ăn vặt", "25k - 45k", "🥟", ["quảng bình", "đồng hới"]),
    # Quảng Trị
    ("Bún Hến Mai Xá", "Bún hến Mai Xá", "Miền Trung", "Món bún", "25k - 40k", "🐚", ["quảng trị"]),
    ("Cháo Vạt Giường", "Cháo vạt giường Quảng Trị", "Miền Trung", "Món nước", "25k - 45k", "🍜", ["quảng trị"]),
    # Quảng Nam (ngoài Mì Quảng, Cao Lầu, Cơm Gà Hội An đã có)
    ("Bánh Hoa Hồng Trắng", "Bánh hoa hồng trắng Hội An", "Miền Trung", "Ăn vặt", "40k - 70k", "🥟", ["quảng nam", "hội an"]),
    # Quảng Ngãi
    ("Don Quảng Ngãi", "Don Quảng Ngãi", "Miền Trung", "Món nước", "20k - 35k", "🐚", ["quảng ngãi"]),
    ("Bún Cá Ngừ Quảng Ngãi", "Bún cá ngừ Quảng Ngãi", "Miền Trung", "Món bún", "30k - 50k", "🐟", ["quảng ngãi"]),
    # Bình Định
    ("Bánh Xèo Tôm Nhảy", "Bánh xèo tôm nhảy Quy Nhơn", "Miền Trung", "Món cơm", "35k - 60k", "🥞", ["bình định", "quy nhơn"]),
    ("Bánh Hỏi Cháo Lòng", "Bánh hỏi cháo lòng Quy Nhơn", "Miền Trung", "Món bún", "30k - 50k", "🥣", ["bình định", "quy nhơn"]),
    # Phú Yên
    ("Bánh Canh Hẹ Phú Yên", "Bánh canh hẹ Phú Yên", "Miền Trung", "Món nước", "25k - 45k", "🍜", ["phú yên", "tuy hòa"]),
    ("Cơm Gà Phú Yên", "Cơm gà Phú Yên", "Miền Trung", "Món cơm", "35k - 55k", "🍗", ["phú yên", "tuy hòa"]),
    # Khánh Hòa
    ("Nem Nướng Ninh Hòa", "Nem nướng Nha Trang", "Miền Trung", "Món bún", "40k - 65k", "🍢", ["khánh hòa", "nha trang", "ninh hòa"]),
    # Ninh Thuận
    ("Bánh Căn Phan Rang", "Bánh căn Phan Rang", "Miền Trung", "Ăn vặt", "25k - 45k", "🥞", ["ninh thuận", "phan rang"]),
    ("Cơm Gà Phan Rang", "Cơm gà Phan Rang", "Miền Trung", "Món cơm", "35k - 55k", "🍗", ["ninh thuận", "phan rang"]),
    # Bình Thuận
    ("Bánh Quai Vạc Phan Thiết", "Bánh quai vạc Phan Thiết", "Miền Trung", "Ăn vặt", "20k - 40k", "🥟", ["bình thuận", "phan thiết", "mũi né"]),
    ("Lẩu Thả Mũi Né", "Lẩu thả Phan Thiết", "Miền Trung", "Món nước", "180k - 350k", "🍲", ["bình thuận", "phan thiết", "mũi né"]),
    # Kon Tum
    ("Gỏi Lá Kon Tum", "Gỏi lá Kon Tum", "Miền Trung", "Ăn vặt", "80k - 150k", "🥗", ["kon tum"]),
    ("Phở Khô Kon Tum", "Phở khô Kon Tum", "Miền Trung", "Món nước", "35k - 55k", "🍜", ["kon tum"]),
    # Gia Lai
    ("Phở Khô Gia Lai (Phở Hai Tô)", "Phở khô Gia Lai", "Miền Trung", "Món nước", "35k - 55k", "🍜", ["gia lai", "pleiku"]),
    ("Bún Cua Thối Pleiku", "Bún cua thối Gia Lai", "Miền Trung", "Món bún", "25k - 45k", "🦀", ["gia lai", "pleiku"]),
    # Đắk Lắk
    ("Bún Đỏ Buôn Ma Thuột", "Bún đỏ Buôn Ma Thuột", "Miền Trung", "Món nước", "30k - 45k", "🍜", ["đắk lắk", "buôn ma thuột"]),
    ("Bánh Ướt Thịt Nướng Ban Mê", "Bánh ướt thịt nướng Buôn Ma Thuột", "Miền Trung", "Món bún", "35k - 55k", "🥩", ["đắk lắk", "buôn ma thuột"]),
    # Đắk Nông
    ("Lẩu Lá Rừng Đắk Nông", "Lẩu lá rừng Đắk Nông", "Miền Trung", "Món nước", "120k - 220k", "🍲", ["đắk nông"]),
    # Lâm Đồng (ngoài Bánh tráng nướng, Lẩu gà lá é đã có)
    ("Bánh Mì Xíu Mại Đà Lạt", "Bánh mì xíu mại Đà Lạt", "Miền Trung", "Món nước", "25k - 45k", "🥖", ["lâm đồng", "đà lạt"]),
    ("Bánh Ướt Lòng Gà Đà Lạt", "Bánh ướt lòng gà Đà Lạt", "Miền Trung", "Món bún", "35k - 55k", "🍗", ["lâm đồng", "đà lạt"]),

    # ===== MIỀN NAM =====
    # Bình Phước
    ("Gỏi Hạt Điều Bình Phước", "Gỏi hạt điều", "Miền Nam", "Ăn vặt", "40k - 80k", "🥗", ["bình phước"]),
    ("Cơm Lam Bình Phước", "Cơm lam Bình Phước", "Miền Nam", "Món cơm", "30k - 50k", "🍚", ["bình phước"]),
    # Tây Ninh
    ("Bánh Canh Trảng Bàng", "Bánh canh Trảng Bàng", "Miền Nam", "Món nước", "40k - 65k", "🍜", ["tây ninh", "trảng bàng"]),
    ("Bò Tơ Tây Ninh", "Bò tơ Tây Ninh", "Miền Nam", "Món cơm", "120k - 250k", "🥩", ["tây ninh"]),
    # Bình Dương
    ("Gỏi Gà Măng Cụt", "Gỏi gà măng cụt", "Miền Nam", "Ăn vặt", "80k - 160k", "🥗", ["bình dương", "lái thiêu"]),
    ("Bánh Bèo Bì Thủ Dầu Một", "Bánh bèo bì Bình Dương", "Miền Nam", "Ăn vặt", "25k - 45k", "🍥", ["bình dương", "thủ dầu một"]),
    # Đồng Nai
    ("Gỏi Bưởi Tân Triều", "Gỏi bưởi Tân Triều", "Miền Nam", "Ăn vặt", "50k - 90k", "🥗", ["đồng nai", "biên hòa"]),
    ("Lẩu Tôm Biên Hòa", "Lẩu tôm Biên Hòa", "Miền Nam", "Món nước", "150k - 280k", "🍲", ["đồng nai", "biên hòa"]),
    # Bà Rịa - Vũng Tàu (ngoài Bánh khọt đã có)
    ("Lẩu Cá Đuối Vũng Tàu", "Lẩu cá đuối Vũng Tàu", "Miền Nam", "Món nước", "150k - 280k", "🍲", ["vũng tàu", "bà rịa"]),
    ("Bông Lan Trứng Muối Vũng Tàu", "Bông lan trứng muối Vũng Tàu", "Miền Nam", "Ăn vặt", "30k - 60k", "🧁", ["vũng tàu", "bà rịa"]),
    # Long An
    ("Lẩu Mắm Long An", "Lẩu mắm Long An", "Miền Nam", "Món nước", "140k - 260k", "🍲", ["long an", "tân an"]),
    ("Bánh Tét Long An", "Bánh tét Long An", "Miền Nam", "Món cơm", "30k - 60k", "🍙", ["long an"]),
    # Tiền Giang
    ("Hủ Tiếu Mỹ Tho", "Hủ tiếu Mỹ Tho", "Miền Nam", "Món nước", "35k - 55k", "🍜", ["tiền giang", "mỹ tho"]),
    ("Chuối Quết Dừa Tiền Giang", "Chuối quết dừa", "Miền Nam", "Ăn vặt", "20k - 35k", "🍌", ["tiền giang", "mỹ tho"]),
    # Bến Tre
    ("Cơm Dừa Bến Tre", "Cơm dừa Bến Tre", "Miền Nam", "Món cơm", "40k - 70k", "🥥", ["bến tre"]),
    ("Bánh Xèo Ốc Gạo", "Bánh xèo ốc gạo Bến Tre", "Miền Nam", "Món cơm", "35k - 60k", "🥞", ["bến tre"]),
    # Trà Vinh
    ("Bún Nước Lèo Trà Vinh", "Bún nước lèo Trà Vinh", "Miền Nam", "Món nước", "30k - 50k", "🍜", ["trà vinh"]),
    ("Bánh Tét Trà Cuôn", "Bánh tét Trà Cuôn", "Miền Nam", "Món cơm", "40k - 80k", "🍙", ["trà vinh"]),
    # Vĩnh Long
    ("Cá Tai Tượng Chiên Xù", "Cá tai tượng chiên xù", "Miền Nam", "Món cơm", "120k - 220k", "🐟", ["vĩnh long"]),
    ("Bánh Xèo Vĩnh Long", "Bánh xèo Vĩnh Long", "Miền Nam", "Món cơm", "35k - 60k", "🥞", ["vĩnh long"]),
    # Đồng Tháp
    ("Hủ Tiếu Sa Đéc", "Hủ tiếu Sa Đéc", "Miền Nam", "Món nước", "30k - 50k", "🍜", ["đồng tháp", "sa đéc", "cao lãnh"]),
    ("Cơm Lá Sen Đồng Tháp", "Cơm lá sen Đồng Tháp", "Miền Nam", "Món cơm", "45k - 85k", "🪷", ["đồng tháp", "cao lãnh"]),
    # An Giang
    ("Bún Cá Long Xuyên", "Bún cá Long Xuyên", "Miền Nam", "Món bún", "30k - 50k", "🐟", ["an giang", "long xuyên", "châu đốc"]),
    ("Bánh Bò Thốt Nốt", "Bánh bò thốt nốt", "Miền Nam", "Ăn vặt", "20k - 40k", "🥞", ["an giang", "châu đốc"]),
    # Kiên Giang
    ("Bún Quậy Phú Quốc", "Bún quậy Phú Quốc", "Miền Nam", "Món nước", "45k - 75k", "🍜", ["kiên giang", "phú quốc", "rạch giá"]),
    ("Bún Cá Kiên Giang", "Bún cá Rạch Giá", "Miền Nam", "Món bún", "35k - 55k", "🐟", ["kiên giang", "rạch giá"]),
    # Cần Thơ
    ("Lẩu Vịt Nấu Chao", "Lẩu vịt nấu chao Cần Thơ", "Miền Nam", "Món nước", "150k - 280k", "🍲", ["cần thơ"]),
    ("Bánh Cống Cần Thơ", "Bánh cống Cần Thơ", "Miền Nam", "Ăn vặt", "25k - 45k", "🥟", ["cần thơ"]),
    # Hậu Giang
    ("Cháo Lòng Cái Tắc", "Cháo lòng Cái Tắc", "Miền Nam", "Món nước", "30k - 50k", "🥣", ["hậu giang", "vị thanh"]),
    ("Lẩu Mắm Hậu Giang", "Lẩu mắm Hậu Giang", "Miền Nam", "Món nước", "120k - 240k", "🍲", ["hậu giang"]),
    # Sóc Trăng
    ("Bún Nước Lèo Sóc Trăng", "Bún nước lèo Sóc Trăng", "Miền Nam", "Món nước", "35k - 55k", "🍜", ["sóc trăng"]),
    ("Bánh Pía Sóc Trăng", "Bánh pía Sóc Trăng", "Miền Nam", "Ăn vặt", "25k - 60k", "🥮", ["sóc trăng"]),
    # Bạc Liêu
    ("Bún Bò Cay Bạc Liêu", "Bún bò cay Bạc Liêu", "Miền Nam", "Món nước", "35k - 55k", "🌶️", ["bạc liêu"]),
    ("Bánh Tằm Ngan Dừa", "Bánh tằm Ngan Dừa", "Miền Nam", "Món bún", "25k - 45k", "🍜", ["bạc liêu"]),
    # Cà Mau
    ("Cua Cà Mau Rang Me", "Cua Cà Mau", "Miền Nam", "Món cơm", "200k - 400k", "🦀", ["cà mau"]),
    ("Lẩu Mắm U Minh", "Lẩu mắm U Minh", "Miền Nam", "Món nước", "150k - 280k", "🍲", ["cà mau"]),]

FOOD_DB = list(CORE_FOODS)
for name, kw, region, ftype, price, emoji, tags in EXTRA_SPECS + PROVINCE_FOODS:
    ingredients, steps = TEMPLATE_RECIPES.get(ftype, TEMPLATE_RECIPES["Ăn vặt"])
    # --- ĐẶC SẢN PHỦ KHẮP 63 TỈNH THÀNH (THEO VÙNG MIỀN) ---
    FOOD_DB.append(
        {
            "name": name,
            "search_kw": kw,
            "region": region,
            "type": ftype,
            "price": price,
            "emoji": emoji,
            "tags": tags,
            "desc": f"Gợi ý {name.lower()} ({region}), dễ tìm quán quanh bạn hoặc đặt ship nhanh.",
            "ingredients": ingredients,
            "steps": steps,
        }
    )

# --- NHẬN DIỆN VÙNG MIỀN TỪ ĐỊA ĐIỂM NGƯỜI DÙNG NHẬP ---
LOCATION_TO_REGION = {
    "Miền Bắc": [
        "hà nội", "hn", "cầu giấy", "hoàn kiếm", "đống đa", "ba đình", "tây hồ",
        "hải phòng", "quảng ninh", "hạ long", "vĩnh phúc", "vĩnh yên", "bắc ninh",
        "hải dương", "nam định", "ninh bình", "thái bình", "lạng sơn", "cao bằng",
        "sapa", "lào cai", "hà giang", "bắc giang", "phú thọ", "thái nguyên",
    ],
    "Miền Trung": [
        "đà nẵng", "huế", "hội an", "quảng nam", "quảng ngãi", "quảng bình",
        "quảng trị", "nha trang", "khánh hòa", "đà lạt", "lâm đồng", "phan thiết",
        "bình thuận", "quy nhơn", "bình định", "phú yên", "nghệ an", "vinh", "hà tĩnh", "thanh hóa",
    ],
    "Miền Nam": [
        "sài gòn", "sg", "hcm", "hồ chí minh", "tp hcm", "quận 1", "quận 3", "quận 7",
        "bình thạnh", "thủ đức", "cần thơ", "vũng tàu", "bình dương", "đồng nai",
        "tây ninh", "mỹ tho", "tiền giang", "bến tre", "an giang", "phú quốc",
        "kiên giang", "sóc trăng", "cà mau", "miền tây", "long an",
    ],
}

def detect_region_from_location(manual_loc):
    if not manual_loc or not manual_loc.strip():
        return None
    loc_lower = manual_loc.lower().strip()
    for region, keywords in LOCATION_TO_REGION.items():
        if any(k in loc_lower for k in keywords):
            return region
    return None

def get_foods_for_location(manual_loc):
    """Trả về (danh_sách_món_phù_hợp, mô_tả_ngắn)"""
    if not manual_loc or not manual_loc.strip():
        return [], ""
    loc_lower = manual_loc.lower().strip()
    exact_tag_matches = [
        f for f in FOOD_DB
        if any(tag in loc_lower or loc_lower in tag for tag in f.get("tags", []))
    ]
    if exact_tag_matches:
        return exact_tag_matches, f"Đặc sản / món phổ biến ở **{manual_loc.strip()}**"

    region = detect_region_from_location(manual_loc)
    if region:
        return [f for f in FOOD_DB if f["region"] == region], f"Món **{region}** gợi ý cho **{manual_loc.strip()}**"
    return [], ""

if "selected_food" not in st.session_state:
    st.session_state.selected_food = random.choice(FOOD_DB)

if "gps_coords" not in st.session_state:
    st.session_state.gps_coords = None

if "last_location" not in st.session_state:
    st.session_state.last_location = ""

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Chào bạn yêu! 🍊 Mình là Bé Cam Ẩm Thực đây. Gõ địa điểm ở thanh bên trái là mình gợi ý ngay đặc sản ở đó! Hôm nay bạn muốn ăn **món nước**, **món cơm**, **ăn vặt** hay **đồ uống**?",
        }
    ]


def build_order_urls(keyword, lat, lon, manual_loc):
    encoded_kw = urllib.parse.quote(keyword)

    city_slug = "ha-noi"
    if manual_loc and manual_loc.strip():
        loc_lower = manual_loc.lower()
        if any(w in loc_lower for w in ["sài gòn", "hcm", "hồ chí minh", "quận", "bình thạnh", "thủ đức"]):
            city_slug = "ho-chi-minh"
        elif "đà nẵng" in loc_lower:
            city_slug = "da-nang"
        elif "hải phòng" in loc_lower:
            city_slug = "hai-phong"
        elif "cần thơ" in loc_lower:
            city_slug = "can-tho"
        elif "huế" in loc_lower:
            city_slug = "hue"
        elif "đà lạt" in loc_lower:
            city_slug = "da-lat"
        elif "nha trang" in loc_lower:
            city_slug = "nha-trang"
        elif "vũng tàu" in loc_lower:
            city_slug = "vung-tau"

    shopeefood_url = f"https://shopeefood.vn/{city_slug}/danh-sach-dia-diem-giao-tan-noi?q={encoded_kw}"

    if manual_loc and manual_loc.strip():
        loc_q = urllib.parse.quote(f"{keyword} gần {manual_loc.strip()}")
        gmaps_url = f"https://www.google.com/maps/search/?api=1&query={loc_q}"
    elif lat and lon:
        gmaps_url = f"https://www.google.com/maps/search/{encoded_kw}/@{lat},{lon},15z"
    else:
        gmaps_url = f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(keyword + ' gần đây')}"

    return shopeefood_url, gmaps_url


def get_bot_reply(prompt):
    p = prompt.lower().strip()

    # 1. Chào hỏi / cảm ơn
    if any(w in p for w in ["hi", "hello", "chào", "xin chào", "hey"]):
        return "Chào bạn nha! 🍊 Hôm nay bạn đang ở tỉnh nào hay đang thèm món gì (món nước, món cơm, ăn vặt, đồ uống, rẻ dưới 35k...)? Cứ nhắn mình chọn cho!"
    if any(w in p for w in ["cảm ơn", "thank", "tks", "ok", "oke", "chốt"]):
        f = st.session_state.selected_food
        return f"Không có chi nè! Chúc bạn ăn **{f['emoji']} {f['name']}** thật ngon miệng nha! 🥰"

    # 2. Tìm theo tên tỉnh/thành hoặc tag địa điểm (dùng lại hàm 63 tỉnh thành)
    loc_foods, loc_label = get_foods_for_location(p)
    if loc_foods:
        f = random.choice(loc_foods)
        st.session_state.selected_food = f
        other_names = ", ".join(x["name"] for x in loc_foods[:4] if x["name"] != f["name"])
        extra = f"\n\nNgoài ra ở đây còn có: *{other_names}*." if other_names else ""
        return f"Ở khu vực này bạn thử ngay **{f['emoji']} {f['name']}** ({f['price']}) nha!{extra}"

    # 3. Tìm trực tiếp theo tên món trong FOOD_DB
    matched_foods = [f for f in FOOD_DB if p in f["name"].lower() or f["search_kw"].lower() in p]
    if matched_foods:
        f = random.choice(matched_foods)
        st.session_state.selected_food = f
        return f"Mình chọn cho bạn **{f['emoji']} {f['name']}** ({f['region']} • {f['price']}).\n\n{f['desc']}"

    # 4. Tìm theo loại món / mức giá / vùng miền
    if any(w in p for w in ["rẻ", "tiết kiệm", "sinh viên", "dưới 35", "30k", "25k"]):
        picks = [f for f in FOOD_DB if any(k in f["price"] for k in ["10k", "15k", "20k", "25k", "30k"])]
        f = random.choice(picks if picks else FOOD_DB)
        st.session_state.selected_food = f
        return f"Món ngon ví mềm nè: **{f['emoji']} {f['name']}** (chỉ khoảng **{f['price']}**)!"
    if any(w in p for w in ["nước", "súp", "cháo", "phở", "lẩu", "nóng"]):
        picks = [f for f in FOOD_DB if f["type"] == "Món nước"]
        f = random.choice(picks)
        st.session_state.selected_food = f
        return f"Làm tô nóng hổi **{f['emoji']} {f['name']}** ({f['price']}) nha! 🍜"
    if any(w in p for w in ["bún", "miến", "mì", "hủ tiếu"]):
        picks = [f for f in FOOD_DB if f["type"] in ["Món bún", "Món nước"]]
        f = random.choice(picks)
        st.session_state.selected_food = f
        return f"Đổi gió với **{f['emoji']} {f['name']}** ({f['price']}) nè! 🥢"
    if any(w in p for w in ["cơm", "no", "trưa", "tối", "xôi"]):
        picks = [f for f in FOOD_DB if f["type"] == "Món cơm"]
        f = random.choice(picks)
        st.session_state.selected_food = f
        return f"Chắc bụng với **{f['emoji']} {f['name']}** ({f['price']}) nha! 🍛"
    if any(w in p for w in ["uống", "trà", "cà phê", "sinh tố", "khát"]):
        picks = [f for f in FOOD_DB if f["type"] == "Đồ uống"]
        f = random.choice(picks)
        st.session_state.selected_food = f
        return f"Giải khát ngay với **{f['emoji']} {f['name']}** ({f['price']}) nha! 🧋"
    if any(w in p for w in ["ăn vặt", "chiều", "buồn miệng", "nhẹ"]):
        picks = [f for f in FOOD_DB if f["type"] == "Ăn vặt"]
        f = random.choice(picks)
        st.session_state.selected_food = f
        return f"Buồn miệng thì chốt đơn **{f['emoji']} {f['name']}** ({f['price']}) liền! 🍢"
    if any(w in p for w in ["nấu", "công thức", "tại nhà", "cách làm"]):
        f = st.session_state.selected_food
        return f"Bạn bấm qua tab **👩‍🍳 Tự nấu tại nhà** ở bên ngoài để xem nguyên liệu & các bước làm **{f['name']}** nha!"

    # 5. Mặc định: vẫn quay ngẫu nhiên 1 món mới chứ không đứng yên
    f = random.choice(FOOD_DB)
    st.session_state.selected_food = f
    return f"Mình chưa rõ ý bạn lắm nhưng mạnh dạn gợi ý **{f['emoji']} {f['name']}** ({f['region']} • {f['price']}) nha! Bạn có thể gõ thẳng tên tỉnh (VD: *Ninh Bình, Huế, Đà Lạt*) hoặc tên món (VD: *món nước, đồ uống, rẻ*) để mình lọc chuẩn hơn."


@st.dialog("🤖 Bé Cam Tư Vấn")
def open_chatbot_dialog():
    chat_box = st.container(height=320)
    with chat_box:
        for msg in st.session_state.messages:
            avatar = "🍊" if msg["role"] == "assistant" else "🧸"
            with st.chat_message(msg["role"], avatar=avatar):
                st.markdown(msg["content"])

    with st.form("chat_dialog_form", clear_on_submit=True):
        prompt = st.text_input(
            "Câu hỏi",
            placeholder="VD: Ninh Bình ăn gì?, món nước, đồ uống, rẻ dưới 35k...",
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button("Gửi 🍊")
        if submitted and prompt.strip():
            user_text = prompt.strip()
            reply = get_bot_reply(user_text)
            st.session_state.messages.append({"role": "user", "content": user_text})
            st.session_state.messages.append({"role": "assistant", "content": reply})
            with chat_box:
                with st.chat_message("user", avatar="🧸"):
                    st.markdown(user_text)
                with st.chat_message("assistant", avatar="🍊"):
                    st.markdown(reply)



st.markdown(
    f"""
<div class="hero-box">
    <h1>🍊 Hôm Nay Ăn Gì? 🍜</h1>
    <p>{len(FOOD_DB)} món ăn & đồ uống • Gợi ý theo địa điểm bạn nhập • Đặt ShopeeFood & tìm quán ~2km</p>
</div>
""",
    unsafe_allow_html=True,
)

# --- SIDEBAR: VỊ TRÍ & BỘ LỌC ---
with st.sidebar:
    st.markdown("### 📍 Vị trí của bạn")
    manual_location = st.text_input(
        "Nhập địa điểm để gợi ý món ở đó:",
        placeholder="VD: Huế, Đà Nẵng, Quận 1, Đà Lạt...",
    )

    loc_foods, loc_label = get_foods_for_location(manual_location)
    # Khi đổi sang một địa điểm mới -> tự động đổi sang 1 món đặc sản ở đó
    if manual_location.strip() != st.session_state.last_location:
        st.session_state.last_location = manual_location.strip()
        if loc_foods:
            st.session_state.selected_food = random.choice(loc_foods)

    if st.button("🛰️ Lấy GPS hiện tại", use_container_width=True):
        loc = get_geolocation(component_key="gps_once")
        if loc and "coords" in loc:
            st.session_state.gps_coords = (
                loc["coords"]["latitude"],
                loc["coords"]["longitude"],
            )

    user_lat, user_lon = (
        st.session_state.gps_coords
        if st.session_state.gps_coords
        else (None, None)
    )

    if user_lat and user_lon:
        st.success(f"🛰️ Đã định vị GPS ({user_lat:.4f}, {user_lon:.4f})")
    if loc_foods:
        st.info(f"📌 {loc_label} ({len(loc_foods)} món)")
        with st.expander(f"📋 Xem {len(loc_foods)} món & địa chỉ quanh {manual_location.strip()}", expanded=True):
            for idx, item in enumerate(loc_foods):
                spf_url, gmaps_url = build_order_urls(
                    item["search_kw"], user_lat, user_lon, manual_location
                )
                st.markdown(
                    f"**{item['emoji']} {item['name']}** ({item['price']})\n"
                    f"↳ [📍 Xem địa chỉ]({gmaps_url}) • [🧡 ShopeeFood]({spf_url})"
                )
                if idx < len(loc_foods) - 1:
                    st.markdown("---")
    elif manual_location.strip():
        st.info(f"📌 Đang tìm quán quanh: **{manual_location.strip()}**")
    elif not (user_lat and user_lon):
        st.caption("Nhập tên tỉnh/thành/quận để app tự gợi ý đặc sản nơi đó.")

    st.markdown("---")
    st.markdown("### 🎛️ Bộ lọc chọn món")
    region_filter = st.selectbox(
        "Chọn vùng miền:",
        ["Tất cả", "Miền Bắc", "Miền Trung", "Miền Nam", "Quốc tế / Phổ biến"],
    )
    type_filter = st.selectbox(
        "Loại món ăn:",
        ["Tất cả", "Món nước", "Món bún", "Món cơm", "Ăn vặt", "Đồ uống"],
    )

    # Ưu tiên danh sách món theo địa điểm nếu người dùng có nhập địa điểm và để vùng miền là "Tất cả"
    base_pool = loc_foods if (loc_foods and region_filter == "Tất cả") else FOOD_DB
    filtered_foods = [
        f
        for f in base_pool
        if (region_filter == "Tất cả" or f["region"] == region_filter)
        and (type_filter == "Tất cả" or f["type"] == type_filter)
    ]

    if st.button("🎲 Quay món ngẫu nhiên!", use_container_width=True):
        pool = filtered_foods if filtered_foods else FOOD_DB
        st.session_state.selected_food = random.choice(pool)

# --- THANH TÌM KIẾM & CHATBOT ---
col_search, col_bot_btn = st.columns([4.2, 1], vertical_alignment="center")

with col_search:
    search_query = st.text_input(
        "🔍 Tìm món ăn:",
        placeholder="Gõ tên món bạn thèm... (VD: bún bò, phở, lẩu, gà rán...)",
        label_visibility="collapsed",
    )

with col_bot_btn:
    if st.button("🍊 Hỏi Bé Cam", use_container_width=True):
        open_chatbot_dialog()

custom_search_kw = None
if search_query:
    q = search_query.lower().strip()
    matched = [
        f
        for f in FOOD_DB
        if q in f["name"].lower()
        or q in f["desc"].lower()
        or any(q in ing.lower() for ing in f["ingredients"])
    ]
    if matched:
        st.session_state.selected_food = matched[0]
        if len(matched) > 1:
            st.caption(
                f"Tìm thấy **{len(matched)} món** khớp với '{search_query}': "
                + ", ".join(m["name"] for m in matched[:8])
                + ("..." if len(matched) > 8 else "")
            )
    else:
        custom_search_kw = search_query.strip()
        spf_custom, gmaps_custom = build_order_urls(
            custom_search_kw, user_lat, user_lon, manual_location
        )
        st.info(
            f"Món **'{custom_search_kw}'** chưa có công thức nấu sẵn, nhưng bạn có thể "
            f"[🧡 đặt ngay trên ShopeeFood]({spf_custom}) hoặc "
            f"[🗺️ tìm quán quanh bạn 2km trên Google Maps]({gmaps_custom})!"
        )

# --- GỢI Ý NHANH CÁC MÓN Ở ĐỊA ĐIỂM VỪA NHẬP ---
if loc_foods and not search_query:
    st.markdown(f"**✨ Gợi ý nhanh tại {manual_location.strip()}:**")
    sample_picks = loc_foods[:5]
    chip_cols = st.columns(len(sample_picks))
    for i, item in enumerate(sample_picks):
        with chip_cols[i]:
            if st.button(
                f"{item['emoji']} {item['name']}",
                key=f"loc_pick_{i}_{item['name']}",
                use_container_width=True,
            ):
                st.session_state.selected_food = item

# --- HIỂN THỊ MÓN ĐANG CHỌN ---
food = st.session_state.selected_food
active_kw = custom_search_kw or food["search_kw"]

st.markdown(
    f"""
<div class="food-card">
    <span class="badge">📍 {food['region']}</span>
    <span class="badge">🍽️ {food['type']}</span>
    <span class="badge">💰 {food['price']}</span>
    <h2 style="color: #EE4D2D; margin-top: 12px; margin-bottom: 6px;">{food['emoji']} {food['name']}</h2>
    <p style="color: #555; font-size: 1.05rem;">{food['desc']}</p>
</div>
""",
    unsafe_allow_html=True,
)

tab_shop, tab_cook = st.tabs(
    ["🛵 Đặt ShopeeFood & Quán quanh bạn (~2km)", "👩‍🍳 Tự nấu tại nhà"]
)

with tab_shop:
    shopeefood_url, gmaps_nearby = build_order_urls(
        active_kw, user_lat, user_lon, manual_location
    )

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.markdown(
            f"""
        <div class="shop-card">
            <strong style="color: #EE4D2D; font-size: 1.1rem;">🧡 Đặt giao tận nơi qua ShopeeFood</strong>
            <p style="color: #666; font-size: 0.95rem; margin: 6px 0 12px 0;">
                Mở danh sách quán bán <b>{active_kw}</b> trên ShopeeFood để xem menu, mã giảm giá và đặt ship ngay.
            </p>
            <a href="{shopeefood_url}" target="_blank" style="display: inline-block; background: #EE4D2D; color: white; padding: 9px 20px; border-radius: 20px; text-decoration: none; font-weight: 700; font-size: 0.95rem;">
                🛵 Đặt ngay trên ShopeeFood ➔
            </a>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with col_s2:
        st.markdown(
            f"""
        <div class="shop-card">
            <strong style="color: #EE4D2D; font-size: 1.1rem;">📍 Quán {active_kw} gần vị trí của bạn nhất (~2km)</strong>
            <p style="color: #666; font-size: 0.95rem; margin: 6px 0 12px 0;">
                Quét các quán đang mở cửa quanh tọa độ hiện tại trên Google Maps để xem đường đi và đánh giá.
            </p>
            <a href="{gmaps_nearby}" target="_blank" style="display: inline-block; background: #FF7B47; color: white; padding: 9px 20px; border-radius: 20px; text-decoration: none; font-weight: 700; font-size: 0.95rem;">
                🗺️ Mở bản đồ quán trong 2km ➔
            </a>
        </div>
        """,
            unsafe_allow_html=True,
        )

with tab_cook:
    st.markdown("#### 🛒 Nguyên liệu cần chuẩn bị")
    for item in food["ingredients"]:
        st.markdown(f"- {item}")
    st.markdown("#### 🔥 Các bước thực hiện")
    for i, step in enumerate(food["steps"], 1):
        st.markdown(f"**Bước {i}:** {step}")
