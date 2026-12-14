
import os
from pathlib import Path
import matplotlib
import matplotlib.pyplot as plt

# 取得目前 Python 檔案所在位置
current_dir = Path(__file__).resolve().parent

# 取得 Streamlit 專案根目錄
project_dir = current_dir.parent

# 設定中文字型路徑
font_path = project_dir / "TaipeiSansTCBeta-Regular.ttf"

# 載入中文字型
if font_path.exists():
    matplotlib.font_manager.fontManager.addfont(str(font_path))

    font_name = matplotlib.font_manager.FontProperties(
        fname=str(font_path)
    ).get_name()

    matplotlib.rcParams['font.family'] = font_name
    print(f"成功載入字型：{font_name}")

else:
    print(f"找不到字型檔：{font_path}")
    matplotlib.rcParams['font.family'] = 'sans-serif'

# 解決負號顯示問題
matplotlib.rcParams['axes.unicode_minus'] = False
