# styles.py (UI/UX 視覺樣式中心)
import streamlit as st

def inject_custom_css():
    st.markdown("""
    <style>
    /* 1. 隱藏預設右側選單與底部署名 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* 讓頂部區塊變透明，不干擾畫面 */
    [data-testid="stHeader"] {
        background-color: transparent !important;
    }

    /* 💥 把側邊欄收起來後的「展開箭頭」改成帥氣黑箭頭 */
    [data-testid="collapsedControl"] {
        background-color: #FFFFFF !important; /* 潔白圓底 */
        color: #000000 !important;            /* 黑色箭頭 */
        border: 2px solid #000000 !important; /* 黑色邊框強化視覺 */
        border-radius: 50% !important;
        box-shadow: 0 4px 8px rgba(0,0,0,0.15) !important;
        margin-top: 10px;
        margin-left: 10px;
        transition: all 0.2s ease-in-out !important;
    }
    
    /* 強制將內部的 SVG 箭頭圖示漆成黑色 */
    [data-testid="collapsedControl"] svg {
        fill: #000000 !important;
        stroke: #000000 !important;
    }
    
    /* 滑鼠懸停時的微特效 */
    [data-testid="collapsedControl"]:hover {
        background-color: #000000 !important; /* 變成黑底 */
        color: #FFFFFF !important;            /* 變成白箭頭 */
    }
    [data-testid="collapsedControl"]:hover svg {
        fill: #FFFFFF !important;
        stroke: #FFFFFF !important;
    }

    /* 2. 主畫面文字與背景設定 */
    [data-testid="stAppViewContainer"] {
        background-color: #FFFFFF !important;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    [data-testid="stMain"], [data-testid="stMain"] p, [data-testid="stMain"] span, 
    [data-testid="stMain"] label, [data-testid="stMain"] div, [data-testid="stMarkdownContainer"] p {
        color: #333333 !important;
    }

    /* 3. 左側側邊欄黃色背景與黑字修正 */
    [data-testid="stSidebar"] {
        background-color: #FFEF65 !important;
    }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3, [data-testid="stSidebar"] h4 {
        color: #333333 !important;
    }

    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #333333 !important;
        border: 1px solid #CCCCCC !important;
    }
    div[data-baseweb="select"] span { color: #333333 !important; }
    div[data-baseweb="select"] svg { fill: #333333 !important; }

    /* 4. 完美拯救認證視窗：強制彈出視窗轉為清晰白字 */
    [data-testid="stModal"], div[role="dialog"], div[role="dialog"] p, div[role="dialog"] label,
    div[role="dialog"] span, div[role="dialog"] h1, div[role="dialog"] h2, div[role="dialog"] h3,
    div[role="dialog"] h4, div[role="dialog"] button[data-testid="stTabsTab"] p {
        color: #FFFFFF !important;
    }

    /* 5. 按鈕與特效 */
    .stButton > button {
        border-radius: 12px !important;
        background: linear-gradient(145deg, #4facfe 0%, #00f2fe 100%) !important;
        color: white !important;
        border: none !important;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1) !important;
        transition: all 0.2s ease-in-out !important;
        font-weight: bold !important;
        font-size: 16px !important;
    }
    .stButton > button:hover {
        transform: translateY(-3px) scale(1.02) !important;
        box-shadow: 0 8px 15px rgba(0,191,255,0.4) !important;
        background: linear-gradient(145deg, #00f2fe 0%, #4facfe 100%) !important;
    }

    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-8px); }
        100% { transform: translateY(0px); }
    }
    .game-title {
        background: linear-gradient(90deg, #ff0844 0%, #ffb199 100%);
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        font-weight: 900;
        font-size: 2.8rem;
        animation: float 3s ease-in-out infinite;
        margin-bottom: 15px;
    }

    @keyframes flash-green {
        0%, 100% { box-shadow: 0 0 5px rgba(76, 175, 80, 0.4); border-color: #4CAF50; }
        50% { box-shadow: 0 0 20px rgba(76, 175, 80, 0.9); border-color: #81C784; }
    }
    .correct-flash {
        animation: flash-green 1s infinite;
        background-color: #E8F5E9 !important;
        color: #2E7D32 !important;
    }
    </style>
    """, unsafe_allow_html=True)