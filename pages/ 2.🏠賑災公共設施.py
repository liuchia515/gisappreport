
import os
import requests
import matplotlib
import matplotlib.pyplot as plt
import streamlit as st
import leafmap.foliumap as leafmap
import pandas as pd

from pathlib import Path
from io import BytesIO
from matplotlib import font_manager


# =====================================================
# 1. Streamlit 頁面設定
# =====================================================

st.set_page_config(
    page_title="臺南市賑災公共設施統計",
    layout="wide"
)


# =====================================================
# 2. 中文字型設定
# =====================================================

current_dir = Path(__file__).resolve().parent
project_dir = current_dir.parent

# 同時檢查專案根目錄及 pages 資料夾
font_candidates = [
    project_dir / "TaipeiSansTCBeta-Regular.ttf",
    current_dir / "TaipeiSansTCBeta-Regular.ttf",
    Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
    Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"),
    Path("/usr/share/fonts/truetype/arphic/uming.ttc"),
]

font_loaded = False

for font_path in font_candidates:
    try:
        if font_path.exists():
            font_manager.fontManager.addfont(str(font_path))

            font_name = font_manager.FontProperties(
                fname=str(font_path)
            ).get_name()

            matplotlib.rcParams["font.family"] = font_name
            font_loaded = True
            break

    except Exception as e:
        print(f"字型載入失敗：{e}")

matplotlib.rcParams["axes.unicode_minus"] = False

if not font_loaded:
    print("未找到中文字型，請確認字型檔是否已上傳 GitHub。")


# =====================================================
# 3. 資料來源
# =====================================================

FIRESTATION_URL = (
    "https://raw.githubusercontent.com/"
    "tim9810/gis_final_exam/refs/heads/main/"
    "%E5%8F%B0%E5%8D%97%E6%B6%88%E9%98%B2%E5%B1%80"
    "wgs84%E5%BA%A7%E6%A8%99utf.csv"
)

REFUGE_URL = (
    "https://raw.githubusercontent.com/"
    "liuchia515/gisappreport/refs/heads/main/"
    "data/%E5%8F%B0%E5%8D%97%E9%81%BF%E9%9B%A3%E6%89%80utf.csv"
)

POLICE_URL = (
    "https://raw.githubusercontent.com/"
    "tim9810/gis_final_exam/refs/heads/main/"
    "PoliceAddress1_utf.csv"
)


# =====================================================
# 4. CSV 資料讀取函式
# =====================================================

@st.cache_data(ttl=3600)
def load_csv(url):

    response = requests.get(
        url,
        timeout=30
    )

    response.raise_for_status()

    df = pd.read_csv(
        BytesIO(response.content),
        encoding="utf-8-sig"
    )

    return df


def prepare_coordinates(df, x_col, y_col):

    df = df.copy()

    df[x_col] = pd.to_numeric(
        df[x_col],
        errors="coerce"
    )

    df[y_col] = pd.to_numeric(
        df[y_col],
        errors="coerce"
    )

    df = df.dropna(
        subset=[x_col, y_col]
    )

    # 排除不合理的經緯度
    df = df[
        df[x_col].between(119, 122)
        & df[y_col].between(21, 26)
    ]

    return df


# =====================================================
# 5. 長條圖繪製函式
# =====================================================

def show_bar_chart(data, title, xlabel, ylabel, color):

    fig, ax = plt.subplots(figsize=(10, 6))

    data.plot(
        kind="bar",
        color=color,
        ax=ax
    )

    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)

    ax.tick_params(
        axis="x",
        rotation=45
    )

    plt.tight_layout()

    st.pyplot(
        fig,
        use_container_width=True
    )

    plt.close(fig)


# =====================================================
# 6. 網站標題
# =====================================================

st.title("臺南市各行政區賑災公共設施統計資料")


# =====================================================
# 7. 消防局資料
# =====================================================

st.header("🚒 臺南市各行政區消防局點位")

st.markdown("""
以下為臺南市各行政區消防局的互動選單，
選擇所需要的行政區可以查看該區消防局數量（可複選）。

地圖標記消防局的位置，包含地址及行政區；
右側資料表則顯示所選行政區的消防局資料。
若未選擇行政區，則顯示全部資料。
""")

try:

    firestation_point = load_csv(FIRESTATION_URL)

    required_columns = [
        "行政區",
        "地址",
        "經度",
        "緯度"
    ]

    missing = [
        col for col in required_columns
        if col not in firestation_point.columns
    ]

    if missing:
        raise ValueError(
            f"消防局資料缺少欄位：{missing}"
        )

    firestation_point = prepare_coordinates(
        firestation_point,
        "經度",
        "緯度"
    )

    option_list = sorted(
        firestation_point["行政區"].dropna().unique().tolist()
    )

    option = st.multiselect(
        "選擇消防局行政區",
        option_list,
        key="firestation_area"
    )

    if option:
        filtered = firestation_point[
            firestation_point["行政區"].isin(option)
        ]
    else:
        filtered = firestation_point

    col1, col2 = st.columns([3, 2])

    with col1:

        st.subheader("消防局地圖")

        m = leafmap.Map(
            center=[23.1, 120.3],
            zoom=10
        )

        m.add_points_from_xy(
            filtered,
            x="經度",
            y="緯度",
            popup=["地址", "行政區"],
            layer_name="消防局點位"
        )

        m.to_streamlit(height=500)

    with col2:

        st.subheader("消防局資料")

        if option:
            st.markdown("### 選取的行政區消防局資料")
        else:
            st.markdown("### 所有行政區消防局資料")

        st.dataframe(
            filtered,
            use_container_width=True
        )

    st.subheader("各行政區消防局數量長條圖")

    firestation_count = (
        firestation_point["行政區"]
        .value_counts()
        .sort_values(ascending=False)
    )

    show_bar_chart(
        firestation_count,
        "各行政區消防局數量",
        "行政區",
        "消防局數量",
        "green"
    )

except Exception as e:

    st.error("消防局資料載入或顯示失敗")
    st.exception(e)


# =====================================================
# 8. 避難所資料
# =====================================================

st.header("🏠 避難所點位資料")

st.markdown("""
以下為臺南市各行政區避難所的互動選單，
選擇所需要的行政區可以查看該區避難所數量（可複選）。

地圖標記避難所位置，包含收容所名稱、地址、
行政區及最大容納人數。
若未選擇行政區，則顯示全部避難所資料。
""")

try:

    refuge_point = load_csv(REFUGE_URL)

    required_columns = [
        "收容所名稱",
        "地址",
        "行政區",
        "最大容納人數",
        "經度",
        "緯度"
    ]

    missing = [
        col for col in required_columns
        if col not in refuge_point.columns
    ]

    if missing:
        raise ValueError(
            f"避難所資料缺少欄位：{missing}"
        )

    refuge_point["最大容納人數"] = pd.to_numeric(
        refuge_point["最大容納人數"],
        errors="coerce"
    )

    refuge_point = prepare_coordinates(
        refuge_point,
        "經度",
        "緯度"
    )

    option_list1 = sorted(
        refuge_point["行政區"].dropna().unique().tolist()
    )

    option1 = st.multiselect(
        "選擇避難所行政區",
        option_list1,
        key="refuge_area"
    )

    if option1:
        filtered1 = refuge_point[
            refuge_point["行政區"].isin(option1)
        ]
    else:
        filtered1 = refuge_point

    tcol1, tcol2 = st.columns([3, 2])

    with tcol1:

        st.subheader("避難所地圖")

        m1 = leafmap.Map(
            center=[23.1, 120.3],
            zoom=10
        )

        m1.add_points_from_xy(
            filtered1,
            x="經度",
            y="緯度",
            popup=[
                "收容所名稱",
                "地址",
                "行政區",
                "最大容納人數"
            ],
            layer_name="避難所點位"
        )

        m1.to_streamlit(height=500)

    with tcol2:

        st.subheader("避難所資料")

        if option1:
            st.markdown("### 選取的行政區避難所資料")
        else:
            st.markdown("### 所有行政區避難所資料")

        st.dataframe(
            filtered1,
            use_container_width=True
        )

    # =================================================
    # 9. 避難所收容人數熱區圖
    # =================================================

    st.subheader("收容人數熱區圖")

    st.markdown("""
    利用避難所的最大收容人數建立熱區圖，
    可以了解臺南市各地區的收容人數分布。

    圖例顏色代表各避難所不同的最大收容人數。
    """)

    heatmap_data = refuge_point.dropna(
        subset=["經度", "緯度", "最大容納人數"]
    )

    m2 = leafmap.Map(
        center=[23.1, 120.3],
        zoom=10
    )

    m2.add_heatmap(
        heatmap_data,
        latitude="緯度",
        longitude="經度",
        value="最大容納人數",
        name="避難所收容人數熱區",
        radius=20
    )

    min_capacity = heatmap_data["最大容納人數"].min()
    max_capacity = heatmap_data["最大容納人數"].max()

    m2.add_colorbar(
        colors=["blue", "green", "yellow", "red"],
        vmin=min_capacity,
        vmax=max_capacity,
        caption="最大容納人數"
    )

    m2.to_streamlit(height=500)

    # =================================================
    # 10. 各行政區收容人數長條圖
    # =================================================

    st.subheader("各行政區收容人數")

    refuge_capacity = (
        refuge_point.groupby("行政區")["最大容納人數"]
        .sum()
        .sort_values(ascending=False)
    )

    show_bar_chart(
        refuge_capacity,
        "各行政區收容人數",
        "行政區",
        "最大收容人數（人）",
        "orange"
    )

except Exception as e:

    st.error("避難所資料載入或顯示失敗")
    st.exception(e)


# =====================================================
# 11. 警察局資料
# =====================================================

st.header("👮 警察局點位資料")

st.markdown("""
以下為臺南市各行政區警察局的互動選單，
選擇所需要的行政區可以查看該區警察局數量（可複選）。

地圖標記警察局位置，包含中文單位名稱、
地址及行政區。
若未選擇行政區，則顯示全部警察局資料。
""")

try:

    police_point = load_csv(POLICE_URL)

    required_columns = [
        "中文單位名稱",
        "地址",
        "行政區",
        "x",
        "y"
    ]

    missing = [
        col for col in required_columns
        if col not in police_point.columns
    ]

    if missing:
        raise ValueError(
            f"警察局資料缺少欄位：{missing}"
        )

    police_point = prepare_coordinates(
        police_point,
        "x",
        "y"
    )

    option_list2 = sorted(
        police_point["行政區"].dropna().unique().tolist()
    )

    option2 = st.multiselect(
        "選擇警察局行政區",
        option_list2,
        key="police_area"
    )

    if option2:
        filtered2 = police_point[
            police_point["行政區"].isin(option2)
        ]
    else:
        filtered2 = police_point

    col3, col4 = st.columns([3, 2])

    with col3:

        st.subheader("警察局地圖")

        m3 = leafmap.Map(
            center=[23.1, 120.3],
            zoom=10
        )

        m3.add_points_from_xy(
            filtered2,
            x="x",
            y="y",
            popup=[
                "中文單位名稱",
                "地址",
                "行政區"
            ],
            layer_name="警察局點位"
        )

        m3.to_streamlit(height=500)

    with col4:

        st.subheader("警察局資料")

        if option2:
            st.markdown("### 選取的行政區警察局資料")
        else:
            st.markdown("### 所有行政區警察局資料")

        st.dataframe(
            filtered2,
            use_container_width=True
        )

    # =================================================
    # 12. 各行政區警察局數量長條圖
    # =================================================

    st.subheader("各行政區警察局數量")

    police_count = (
        police_point["行政區"]
        .value_counts()
        .sort_values(ascending=False)
    )

    show_bar_chart(
        police_count,
        "各行政區警察局數量",
        "行政區",
        "警察局數量",
        "blue"
    )

except Exception as e:

    st.error("警察局資料載入或顯示失敗")
    st.exception(e)


# =====================================================
# 13. 網站結尾
# =====================================================

st.divider()

st.caption(
    "臺南市各行政區賑災公共設施統計資料"
)
