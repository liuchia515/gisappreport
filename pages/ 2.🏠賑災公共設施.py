
import matplotlib
import matplotlib.pyplot as plt
import streamlit as st
import leafmap.foliumap as leafmap
import geopandas as gpd
import pandas as pd
import requests
import os

from pathlib import Path

# 設定中文字型
current_dir = Path(__file__).resolve().parent
project_dir = current_dir.parent

font_path = project_dir / "TaipeiSansTCBeta-Regular.ttf"

try:
    if font_path.exists():
        matplotlib.font_manager.fontManager.addfont(str(font_path))

        font_name = matplotlib.font_manager.FontProperties(
            fname=str(font_path)
        ).get_name()

        matplotlib.rcParams['font.family'] = font_name
        print("中文字型載入成功：", font_name)
    else:
        print("找不到中文字型，使用系統預設字型")

except Exception as e:
    print("字型載入失敗：", e)

matplotlib.rcParams['axes.unicode_minus'] = False

st.set_page_config(layout="wide")

st.title("臺南市各行政區賑災公共設施統計資料")

st.title("臺南市各行政區賑災公共設施統計資料")

st.success("測試：標題後的程式正常執行")

st.header(":fire_engine:臺南市各行政區消防局點位")

st.success("測試：消防局區塊正常執行")
