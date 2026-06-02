import streamlit as st
import random
import time
import math
import os
import json
import streamlit.components.v1 as components

# 匯入自訂拆分模組
from questions import QUESTIONS  
from styles import inject_custom_css
from user_manager import load_users, save_user, verify_user, check_username_exists, get_user_data, update_user_data
from leaderboard import save_to_leaderboard, draw_leaderboard_ui

# 設定網頁架構與注入美化樣式
st.set_page_config(page_title="歡迎來到知識王", layout="wide", initial_sidebar_state="expanded")
inject_custom_css()

# ==========================================
# 🔍 全域字體級別放大 與 明亮黃色活力美化樣式
# ==========================================
st.markdown("""
    <style>
    /* 1. 放大所有基礎文字、段落、標籤與一般區塊 */
    html, body, p, span, label, input, .stWidgetLabel, div[data-testid="stMarkdownContainer"] p {
        font-size: 18px !important;
        line-height: 1.6 !important;
    }
    
    /* 2. 放大標題系列，讓主標題更有氣勢 */
    h1, .game-title { font-size: 42px !important; font-weight: 900 !important; }
    h2 { font-size: 32px !important; font-weight: 800 !important; }
    h3 { font-size: 26px !important; font-weight: 700 !important; }
    h4 { font-size: 22px !important; font-weight: 600 !important; }
    .stButton>button p { font-size: 20px !important; font-weight: bold !important; }
    .stTextInput input, .stSelectbox div { font-size: 18px !important; }
    div[data-testid="stSidebar"] .stButton>button p { font-size: 14px !important; font-weight: bold !important; }
    
    /* 💛 恢復為原本舒適的明亮基調，並優化左側選單 */
    div[data-testid="stSidebar"] {
        background-color: #FDFBF7 !important; /* 柔和淺象牙米黃底色 */
    }
    div[data-testid="stSidebar"] .stMarkdown, div[data-testid="stSidebar"] p {
        color: #333333 !important;
    }
    
    /* 🛠️ 重新徹底改造左側與全域 Radio 功能選單 */
    div[data-testid="stRadio"] > div {
        background-color: #FFFDEE !important;
        padding: 12px !important;
        border-radius: 14px !important;
        border: 2px solid #FFF59D !important;
        gap: 10px !important;
    }
    
    /* 未選中的選項塊：仿無框線圖片文字按鈕質感 */
    div[data-testid="stRadio"] div[data-testid="stRadioByValue"] {
        background-color: #FFFFFF !important;
        border-radius: 10px !important;
        border: 1px solid #FFF9C4 !important;
        padding: 6px 14px !important;
        transition: all 0.2s ease-in-out !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02) !important;
    }
    
    /* 滑過選項時的亮黃色微光反饋 */
    div[data-testid="stRadio"] div[data-testid="stRadioByValue"]:hover {
        background-color: #FFF9C4 !important;
        border-color: #FBC02D !important;
        cursor: pointer;
    }
    
    /* ✨ 當 Radio 被選中時，強制轉為黃金主題色與白字 */
    div[data-testid="stRadio"] div[data-testid="stRadioByValue"]:has(input[checked]) {
        background-color: #FBC02D !important; /* 黃金主題色 */
        border-color: #F57F17 !important;
        box-shadow: 0 4px 8px rgba(251, 192, 45, 0.3) !important;
    }
    
    /* 讓選中狀態下的文字變白、加粗 */
    div[data-testid="stRadio"] div[data-testid="stRadioByValue"]:has(input[checked]) p {
        color: #FFFFFF !important;
        font-weight: 800 !important;
    }
    
    /* 一般狀態下的選單文字顏色 */
    div[data-testid="stRadio"] div[data-testid="stRadioByValue"] p {
        font-size: 19px !important;
        color: #444444 !important;
        font-weight: 600 !important;
    }
    
    /* 隱藏原生 Streamlit Radio 的小圓點，達成極簡按鈕化 */
    div[data-testid="stRadio"] input[type="radio"] {
        display: none !important;
    }
    div[data-id="stRadioOptionText"] {
        margin-left: 0px !important;
        padding-left: 0px !important;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 📈 永久累積等級計算核心函式 (每2000分一級)
# ==========================================
def calculate_level_and_progress(total_score):
    """根據永久累積得分計算等級（每2000分一級）"""
    if total_score < 2000:
        lvl = 1
        current_lvl_base = 0
        next_lvl_need = 2000
    else:
        extra_score = total_score - 2000
        extra_levels = extra_score // 2000
        lvl = 2 + extra_levels
        current_lvl_base = 2000 + (extra_levels * 2000)
        next_lvl_need = current_lvl_base + 2000
        
    progress_denominator = next_lvl_need - current_lvl_base
    progress_numerator = total_score - current_lvl_base
    progress_percent = min(1.0, max(0.0, progress_numerator / progress_denominator))
    
    return lvl, progress_percent, next_lvl_need

def init_game():
    st.session_state.q_index = 0
    st.session_state.score = 0
    st.session_state.game_over = False
    st.session_state.game_active = False 
    st.session_state.feedback = ""
    st.session_state.streak = 0
    st.session_state.phase = 'reading'
    st.session_state.score_saved = False 
    st.session_state.player_rank = -1 
    st.session_state.selected_option = "" 
    st.session_state.earned_coins = 0
    st.session_state.balloons_triggered = False  
    
    k_num = min(5, len(QUESTIONS))
    st.session_state.current_game_questions = random.sample(QUESTIONS, k=k_num)
    
    st.session_state.shuffled_options = []
    for q in st.session_state.current_game_questions:
        opts = q["options"].copy()
        random.shuffle(opts)
        st.session_state.shuffled_options.append(opts)
    st.session_state.time_left = 3 

# 初始化 Session State 變數
if 'player_name' not in st.session_state: st.session_state.player_name = ""
if 'pity_count' not in st.session_state: st.session_state.pity_count = 0  
if 'wheel_angle' not in st.session_state: st.session_state.wheel_angle = 0  
if 'old_wheel_angle' not in st.session_state: st.session_state.old_wheel_angle = 0  
if 'last_prize' not in st.session_state: st.session_state.last_prize = None  
if 'is_multi_spin' not in st.session_state: st.session_state.is_multi_spin = False
if 'multi_results_list' not in st.session_state: st.session_state.multi_results_list = None
if 'current_multi_idx' not in st.session_state: st.session_state.current_multi_idx = 0

if 'current_game_questions' not in st.session_state:
    init_game()

# ==========================================
# 🛑 全局頂部工具列 (含右上角安全登出按鈕)
# ==========================================
top_bar_l, top_bar_r = st.columns([6, 1])
with top_bar_r:
    if st.session_state.player_name != "":
        if st.button("🚪 登出", key="global_logout_action", use_container_width=True):
            st.session_state.player_name = ""
            init_game()
            st.toast("👋 已成功安全登出挑戰者系統！", icon="ℹ️")
            time.sleep(0.4)
            st.rerun()

# ==========================================
# 🍔 左側玩家狀態與導覽列
# ==========================================
with st.sidebar:
    if st.session_state.player_name != "":
        u_info = get_user_data(st.session_state.player_name)
        style_type = u_info.get("avatar_style", "avataaars")
        seed_code = u_info.get("avatar_seed", st.session_state.player_name)
        avatar_url = f"https://api.dicebear.com/7.x/{style_type}/svg?seed={seed_code}&backgroundColor=b6e3f4"
        
        total_score = u_info.get("total_score", 0)
        perm_lvl, perm_progress, next_need = calculate_level_and_progress(total_score)
        coins_num = u_info.get('coins', 0)
        
        html_card = (
            f'<div style="background-color: #ffffff; padding: 25px 15px 20px 15px; border-radius: 16px; border: 2px solid #FFF59D; text-align: center; position: relative; margin-top: 15px; margin-bottom: 25px; box-shadow: 0 4px 10px rgba(0,0,0,0.02);">'
            f'<div style="position: absolute; top: -10px; right: -5px; background-color: #FF3D00; color: white; padding: 2px 8px; border-radius: 20px; font-weight: bold; font-size: 13px; box-shadow: 0 2px 5px rgba(0,0,0,0.2); z-index: 999;">Lv.{perm_lvl}</div>'
            f'<div style="display: flex; justify-content: center; margin-bottom: 15px;"><img src="{avatar_url}" width="95" height="95" style="border-radius: 50%; object-fit: cover;" /></div>'
            f'<h3 style="margin: 5px 0; color: #333333; font-weight: 900; font-size: 24px; text-align: center;">{st.session_state.player_name}</h3>'
            f'<div style="background: #FFFDEE; border-radius: 8px; padding: 8px; margin-top: 12px; border: 1px solid #FFE082;"><h5 style="margin: 0; color: #FF8F00; font-size: 18px; font-weight: bold; text-align: center;">🪙 {coins_num}</h5></div>'
            f'</div>'
        )
        
        st.markdown(html_card, unsafe_allow_html=True)
        
        menu_options = ["🎮 挑戰玩遊戲", "🏠 個人空間", "🎡 幸運大轉盤", "🎒 挑戰者背包", "🏆 榮譽排行榜", "ℹ️ 開發者資訊"]
    else:
        st.markdown("### 🧭 知識王系統導覽")
        menu_options = ["🎮 挑戰玩遊戲", "🏆 榮譽排行榜", "ℹ️ 開發者資訊"]
        perm_lvl, perm_progress, next_need = 1, 0.0, 2000
    
    page = st.radio("", menu_options, key="current_page")

# ==========================================
# 🔐 彈出式認證視窗
# ==========================================
@st.dialog("🔐 知識王挑戰者認證中心")
def show_auth_dialog():
    t1, t2 = st.tabs(["登入", "註冊"])
    with t1:
        u = st.text_input("請輸入帳號：", key="l_u").strip()
        p = st.text_input("請輸入密碼：", type="password", key="l_p")
        if st.button("確認登入並開始挑戰", use_container_width=True):
            res = verify_user(u, p)
            if res == 'SUCCESS':
                st.session_state.player_name = get_user_data(u)["display_name"]
                init_game()
                st.rerun()
            else: st.error("❌ 帳號或密碼錯誤！")
    with t2:
        ru = st.text_input("請設定新帳號名字：", max_chars=10, key="r_u").strip()
        rp = st.text_input("請設定密碼：", type="password", key="r_p")
        if st.button("註冊帳號", use_container_width=True):
            if check_username_exists(ru): st.error("❌ 名字已被使用！")
            elif not ru or not rp: st.warning("請填寫完整欄位！")
            else:
                save_user(ru, rp)
                st.session_state.player_name = ru
                init_game()
                st.success("🎉 註冊成功！已免費發放 1000 金幣開局新手禮包！")
                time.sleep(0.5)
                st.rerun()

# ==========================================
# 👑 核心動作處理器
# ==========================================
def start_game_action(selected_item):
    st.session_state.game_active = True
    st.session_state.time_left = 3 
    st.session_state.phase = 'reading'
    
    inventory_updates = {}
    if selected_item == "消除卡":
        inventory_updates["delete_wrong"] = -1
        for i, q in enumerate(st.session_state.current_game_questions):
            wrong_opts = [o for o in st.session_state.shuffled_options[i] if o != q["answer"]]
            if wrong_opts: 
                st.session_state.shuffled_options[i].remove(random.choice(wrong_opts))
    elif selected_item == "衝刺卡":
        inventory_updates["sprint"] = -1
        st.session_state.score += 100
    elif selected_item == "狂暴卡":
        inventory_updates["berserk"] = -1
        st.session_state.score += 200
    elif selected_item == "神聖卡":
        inventory_updates["holy"] = -1
        st.session_state.score += 300
        
    if inventory_updates:
        update_user_data(st.session_state.player_name, inventory_change=inventory_updates)

def answer_action(opt, correct_ans):
    st.session_state.selected_option = opt
    if opt == correct_ans:
        st.session_state.streak += 1
        bonus = (st.session_state.time_left ** 2) + 100 + (st.session_state.streak - 1) * 50
        st.session_state.score += bonus
        st.session_state.feedback = f"✅ 答對了！暴賺 {bonus} 分！"
    else:
        st.session_state.score = max(0, st.session_state.score - 50)
        st.session_state.streak = 0
        st.session_state.feedback = f"❌ 答錯囉！正確答案是：「{correct_ans}」"
    st.session_state.phase = 'resting'
    st.session_state.time_left = 3

# ==========================================
# 🌐 各分頁主要邏輯
# ==========================================
if page == "🎮 挑戰玩遊戲":
    st.markdown('<div class="game-title">⚡ 知識王極速挑戰</div>', unsafe_allow_html=True)
    st.divider()
    
    if st.session_state.player_name == "":
        st.markdown("""
        <div style="background-color: #EBF3FE; border-left: 6px solid #2196F3; padding: 20px; border-radius: 12px; margin-bottom: 25px;">
            <h4 style="margin-top:0; color:#1565C0; font-size:24px;">📢 遊戲說明</h4>
            <p style="margin:5px 0;">歡迎來到知識王大挑戰！本遊戲包含 5 題精心挑選的考題。</p>
            <p style="margin:5px 0;"><b>遊戲流程</b>：📖 3秒看題 ➔ ⏱️ 10秒搶答 ➔ 🔄 3秒休息。</p>
            <p style="margin:5px 0;">每局只能使用<b>一種道具</b>！</p>
        </div>
        """, unsafe_allow_html=True)
        st.info("💡 系統偵測到您尚未登入，請點擊下方按鈕開啟登入窗口。")
        if st.button("點此登入 / 註冊開始遊戲", use_container_width=True): 
            show_auth_dialog()
    else:
        if not st.session_state.game_over and not st.session_state.game_active:
            st.write("")
            st.markdown('<div class="lobby-zone">', unsafe_allow_html=True)
            st.markdown("### 🎒 戰前道具裝備整備（單局限用一個道具）")
            
            u_data = get_user_data(st.session_state.player_name)
            inv = u_data.get("inventory", {})
            
            item_options = ["🚫 不使用道具卡"]
            item_map = {}
            
            if inv.get('delete_wrong', 0) > 0:
                label = f"❌ 消除卡：消除一個錯誤選項 (剩餘: {inv['delete_wrong']} 個)"
                item_options.append(label)
                item_map[label] = "消除卡"
            if inv.get('sprint', 0) > 0:
                label = f"🏃‍♂️ 衝刺卡：開局加100分 (剩餘: {inv['sprint']} 個)"
                item_options.append(label)
                item_map[label] = "衝刺卡"
            if inv.get('berserk', 0) > 0:
                label = f"🔥 狂暴卡：開局加200分 (剩餘: {inv['berserk']} 個)"
                item_options.append(label)
                item_map[label] = "狂暴卡"
            if inv.get('holy', 0) > 0:
                label = f"👑 神聖卡：開局加300分 (剩餘: {inv['holy']} 個)"
                item_options.append(label)
                item_map[label] = "神聖卡"
                
            chosen_label = st.radio("請選取本局要裝備的卡片：", item_options, index=0)
            chosen_item = item_map.get(chosen_label, "無")
            
            st.write("")
            st.button(
                "🚀 披上戰袍，開始正式答題挑戰！", 
                use_container_width=True, 
                on_click=start_game_action,
                args=(chosen_item,)
            )
            st.markdown('</div>', unsafe_allow_html=True)

        elif not st.session_state.game_over and st.session_state.game_active:
            st.markdown("""
                <style>
                .lobby-zone {
                    display: none !important;
                    visibility: hidden !important;
                    opacity: 0 !important;
                    height: 0px !important;
                    overflow: hidden !important;
                    pointer-events: none !important;
                    background-color: #FFFFFF !important;
                }
                </style>
            """, unsafe_allow_html=True)

            current_q = st.session_state.q_index
            q_data = st.session_state.current_game_questions[current_q]
            
            if st.session_state.time_left <= 0:
                if st.session_state.phase == 'reading':
                    st.session_state.phase = 'answering'
                    st.session_state.time_left = 10
                elif st.session_state.phase == 'answering':
                    st.session_state.score = max(0, st.session_state.score - 50)
                    st.session_state.streak = 0
                    st.session_state.feedback = f"⏰ 時間到！正確答案是：「{q_data['answer']}」"
                    st.session_state.phase = 'resting'
                    st.session_state.time_left = 3
                elif st.session_state.phase == 'resting':
                    if current_q == len(st.session_state.current_game_questions) - 1: 
                        st.session_state.game_over = True
                    else:
                        st.session_state.q_index += 1
                        st.session_state.phase = 'reading'
                        st.session_state.time_left = 3
                        st.session_state.feedback = ""
                        st.session_state.selected_option = ""
                st.rerun()

            phase_zh = {"reading": "📖 準備讀題", "answering": "⏱️ 緊張作答中", "resting": "🔄 倒數休息"}[st.session_state.phase]
            
            st.markdown(f"📊 **第 {current_q+1}/5 題** | 狀態：**{phase_zh}** | 連擊：**{st.session_state.streak}**")
            st.markdown(f"""
                <div style="background-color: #FFF3E0; border-left: 6px solid #FF9800; padding: 15px 20px; border-radius: 10px; margin-bottom: 15px;">
                    <span style="font-size: 30px; font-weight: 900; color: #E65100;">⏳ 剩餘倒數時間：{st.session_state.time_left} 秒</span>
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
                <div style="font-size: 24px; font-weight: 700; color: #333333; margin-bottom: 15px;">
                    ❓ 題目：{q_data['question']}
                </div>
            """, unsafe_allow_html=True)
            
            max_possible_score = 2500
            progress_percent = min(st.session_state.score / max_possible_score, 1.0)
            st.progress(progress_percent, text=f"🏆 當前累積積分進度：{st.session_state.score} / {max_possible_score} 分")
            
            cols = st.columns(2)
            for idx, opt in enumerate(st.session_state.shuffled_options[current_q]):
                with cols[idx % 2]:
                    if st.session_state.phase == 'answering':
                        st.button(opt, use_container_width=True, key=f"opt_{idx}", on_click=answer_action, args=(opt, q_data["answer"]))
                    elif st.session_state.phase == 'resting' or st.session_state.phase == 'reading':
                        if st.session_state.phase == 'resting':
                            if opt == q_data["answer"]: 
                                st.markdown(f'<div style="background-color:#E8F5E9; color:#2E7D32; padding:15px; border-radius:10px; text-align:center; font-weight:bold; font-size:20px; border:2px solid #4CAF50;">✅ {opt}</div>', unsafe_allow_html=True)
                            elif opt == st.session_state.selected_option: 
                                st.markdown(f'<div style="background-color:#FFEBEE; color:#C62828; padding:15px; border-radius:10px; text-align:center; font-weight:bold; font-size:20px; border:2px solid #F44336;">❌ {opt}</div>', unsafe_allow_html=True)
                            else: 
                                st.markdown(f'<div style="background-color:#F5F5F5; color:#9E9E9E; padding:15px; border-radius:10px; text-align:center; font-size:20px; border:2px solid #E0E0E0;">{opt}</div>', unsafe_allow_html=True)
                        else:
                            st.button(opt, use_container_width=True, key=f"opt_dis_{idx}", disabled=True)

            if st.session_state.feedback: 
                st.info(st.session_state.feedback)

            time.sleep(1)
            st.session_state.time_left -= 1
            st.rerun()

        else:
            # ==========================================
            # 🛠️ 修正區：重新相容寫法，避免 score_change 參數錯誤
            # ==========================================
            if not st.session_state.score_saved:
                final_rank = save_to_leaderboard(st.session_state.player_name, st.session_state.score)
                st.session_state.player_rank = final_rank
                st.session_state.earned_coins = math.ceil(st.session_state.score / 10)
                
                # 安全調用：僅傳入確定存在的 coins_change，其餘欄位透過字典相容更新
                update_user_data(st.session_state.player_name, coins_change=st.session_state.earned_coins)
                
                # 如果要同步累加 user 的總分欄位，在背後安全重寫入
                try:
                    users = load_users()
                    if st.session_state.player_name in users:
                        users[st.session_state.player_name]["total_score"] = users[st.session_state.player_name].get("total_score", 0) + st.session_state.score
                        with open("users.json", "w", encoding="utf-8") as f:
                            json.dump(users, f, ensure_ascii=False, indent=4)
                except:
                    pass
                
                st.session_state.score_saved = True
                st.rerun()

            if 0 < st.session_state.player_rank <= 3 and not st.session_state.get('balloons_triggered', False):
                st.balloons()
                st.session_state.balloons_triggered = True  

            st.subheader(f"🏁 最終戰果：{st.session_state.score} 分！")
            
            if 0 < st.session_state.player_rank <= 3:
                st.markdown(f"### 🎉 榮登名人堂！世界排名第 {st.session_state.player_rank} 名！")
            
            st.success(f"🪙 戰利品：獲得 {st.session_state.earned_coins}金幣！本次排名第 {st.session_state.player_rank} 名！")
            
            st.markdown("### 🏆 全服榮譽排行榜 (即時戰報)")
            
            board_list = []
            if os.path.exists("leaderboard.json"):
                try:
                    with open("leaderboard.json", "r", encoding="utf-8") as f: board_list = json.load(f)
                except: pass
                
            if not board_list:
                board_list = [{"name": st.session_state.player_name, "score": st.session_state.score}]
            else:
                if not any(x.get('name') == st.session_state.player_name for x in board_list):
                    board_list.append({"name": st.session_state.player_name, "score": st.session_state.score})
                    
            board_list = sorted(board_list, key=lambda x: x.get('score', 0), reverse=True)
            
            p_idx = -1
            for i, v in enumerate(board_list):
                if v.get('name') == st.session_state.player_name and v.get('score', 0) == st.session_state.score:
                    p_idx = i
                    break
            
            if p_idx == -1:
                p_idx = next((i for i, v in enumerate(board_list) if v.get('name') == st.session_state.player_name), -1)
                    
            shown_ellipsis_top = False
            shown_ellipsis_bottom = False
            
            for idx, entry in enumerate(board_list):
                rank = idx + 1
                name = entry.get('name', '未知挑戰者')
                score = entry.get('score', 0)
                
                if rank <= 3 or (p_idx - 1 <= idx <= p_idx + 1):
                    if idx == p_idx:
                        st.markdown(f"""<div style="background-color: #FFF9C4; padding: 15px; border-radius: 8px; border-left: 6px solid #FBC02D; margin: 6px 0; font-weight: bold; color: #33; font-size:20px;">
                            🔥 第 {rank} 名：{name} ➔ {score} 分
                        </div>""", unsafe_allow_html=True)
                    else:
                        st.markdown(f"🏅 第 {rank} 名：{name} ➔ {score} 分")
                
                elif 3 < rank < p_idx and not shown_ellipsis_top:
                    st.markdown("<h4 style='margin: 10px 0 10px 40px; color: #BBB; letter-spacing: 5px;'>• • • • • •</h4>", unsafe_allow_html=True)
                    shown_ellipsis_top = True
                    
                elif idx > p_idx + 1 and not shown_ellipsis_bottom:
                    st.markdown("<h4 style='margin: 10px 0 10px 40px; color: #BBB; letter-spacing: 5px;'>• • • • • •</h4>", unsafe_allow_html=True)
                    shown_ellipsis_bottom = True

            if st.button("🔄 再來一局", use_container_width=True): 
                init_game()
                st.rerun()

elif page == "🏠 個人空間":
    st.markdown('<div class="game-title">🏠 專屬個人空間</div>', unsafe_allow_html=True)
    st.divider()
    if st.session_state.player_name == "":
        st.warning("🔒 請先登入帳號！")
    else:
        u_data = get_user_data(st.session_state.player_name)
        
        col_st1, col_st2, col_st3 = st.columns(3)
        col_st1.metric("當前等級", f"Lv.{perm_lvl}")
        col_st2.metric("累積總積分", f"{total_score} 分")
        col_st3.metric("下一級所需積分", f"{next_need} 分")
        
        st.progress(perm_progress)
        st.divider()
        
        st.markdown("### 🎭 自訂你的專屬頭像")
        col_av1, col_av2 = st.columns([1, 2])
        style_mapping = {
            "經典人像 (Avataaars)": "avataaars", "未來機器人 (Bottts)": "bottts",
            "8-Bit像素風 (Pixel Art)": "pixel-art", "奇幻動漫 (Lorelei)": "lorelei"
        }
        with col_av2:
            selected_style_label = st.selectbox("1. 選擇頭像畫風類型：", list(style_mapping.keys()), index=list(style_mapping.values()).index(u_data.get("avatar_style", "avataaars")))
            chosen_style = style_mapping[selected_style_label]
            chosen_seed = st.text_input("2. 輸入頭像隨機生成碼：", value=u_data.get("avatar_seed", st.session_state.player_name), max_chars=20).strip()
            if st.button("💾 儲存並替換新頭像造型", use_container_width=True):
                if chosen_seed:
                    update_user_data(st.session_state.player_name, avatar_style=chosen_style, avatar_seed=chosen_seed)
                    st.toast("🎨 頭像更換成功！", icon="✨")
                    time.sleep(0.5)
                    st.rerun()
        with col_av1:
            preview_url = f"https://api.dicebear.com/7.x/{chosen_style}/svg?seed={chosen_seed if chosen_seed else 'lucky'}&backgroundColor=b6e3f4"
            st.markdown(f'<div style="text-align: center; padding: 10px;"><img src="{preview_url}" width="150" style="border-radius: 50%; border: 5px solid #FFD700; box-shadow: 0 4px 10px rgba(0,0,0,0.15);"></div>', unsafe_allow_html=True)
            
        st.divider()
        st.markdown("### 🔐 修改密碼")
        old_pw = st.text_input("🔑 請輸入「舊密碼」進行驗證：", type="password", key="pwd_old_field")
        new_pw = st.text_input("✨ 請輸入「新密碼」：", type="password", key="pwd_new_field")
        confirm_pw = st.text_input("🔁 再次輸入「新密碼」以供確認：", type="password", key="pwd_confirm_field")
        
        if st.button("🔒 確認變更密碼", use_container_width=True, key="submit_change_password_btn"):
            if not old_pw or not new_pw or not confirm_pw: st.warning("⚠️ 密碼變更失敗：請填寫所有必要的密碼欄位！")
            elif new_pw != confirm_pw: st.error("❌ 密碼變更失敗：兩次輸入的新密碼並不相符，請重新確認！")
            elif verify_user(st.session_state.player_name, old_pw) != 'SUCCESS': st.error("❌ 密碼變更失敗：舊密碼驗證錯誤！")
            else:
                update_user_data(st.session_state.player_name, password_change=new_pw)
                st.success("🎉 密碼修改成功！新密碼已即時生效，請妥善保管。")
                time.sleep(1.0)
                st.rerun()

elif page == "🎡 幸運大轉盤":
    st.markdown('<h1 style="color: #333333; font-weight: 800; margin-bottom:20px;">🎡 幸運福利大轉盤</h1>', unsafe_allow_html=True)
    if st.session_state.player_name == "": 
        st.warning("🔒 請先登入帳號！")
    else:
        u_data = get_user_data(st.session_state.player_name)
        current_coins = u_data.get('coins', 0)
        
        st.markdown(f'''
        <div style="font-size: 18px; margin-bottom: 15px; color: #333333;">
            🎰 <b>當前資金：</b> 🪙 <span style="color:#2E7D32; font-weight:bold; background-color:#E8F5E9; padding:4px 10px; border-radius:4px; border: 1px solid #C8E6C9;">{current_coins}</span>
        </div>
        ''', unsafe_allow_html=True)
        
        st.markdown(f'<div style="background-color: #E3F2FD; color: #0D47A1; padding: 12px; border-radius: 6px; border: 1px solid #BBDEFB; margin-bottom: 25px; font-size:16px;">🍀 目前連續未中獎次數：<span style="font-weight:bold; color:#E65100;">{st.session_state.pity_count} / 5</span> （達到 5 次後，下一次必定中道具！十連抽亦會即時觸發累積與保底！）</div>', unsafe_allow_html=True)
        
        col_wheel, col_info = st.columns([1.1, 0.9])
        
        prize_pool = [
            {"id": "nothing", "name": "🎯 沒中獎", "msg": "💨 太可惜了！差一點點就中獎，再接再厲！", "type": "nothing", "weight": 50, "min_deg": 15, "max_deg": 165},
            {"id": "delete_wrong", "name": "❌ 消除卡", "msg": "🎉 恭喜獲得【消除卡】！", "type": "item", "weight": 25, "min_deg": 195, "max_deg": 255},
            {"id": "sprint", "name": "🏃‍♂️ 衝刺卡", "msg": "🎉 恭喜獲得【衝刺卡】！", "type": "item", "weight": 10, "min_deg": 275, "max_deg": 295},
            {"id": "berserk", "name": "🔥 狂暴卡", "msg": "🎉 恭喜獲得【狂暴卡】！", "type": "item", "weight": 8, "min_deg": 312, "max_deg": 328},
            {"id": "holy", "name": "👑 神聖卡", "msg": "🎉 恭喜獲得【神聖卡】！", "type": "item", "weight": 7, "min_deg": 340, "max_deg": 355}
        ]
        
        is_multi_spin = st.session_state.get('is_multi_spin', False)
        transition_speed = "0.2s" if is_multi_spin else "2s"
        
        with col_wheel:
            wheel_html = f"""
            <div style="display: flex; justify-content: center; align-items: center; background-color: #ffffff; height: 340px; font-family: sans-serif;">
                <div style="position: relative; width: 300px; height: 300px;">
                    <div id="wheel" style="width: 100%; height: 100%; border-radius: 50%; border: 6px solid #455A64; background: conic-gradient(#78909C 0% 50%, #1E88E5 50% 75%, #FDD835 75% 85%, #FB8C00 85% 93%, #8E24AA 93% 100%); box-shadow: 0 8px 24px rgba(0,0,0,0.15); position: relative; overflow: hidden; transform: rotate({st.session_state.old_wheel_angle}deg);">
                        <div style="position: absolute; top: 50%; left: 50%; width: 135px; height: 30px; margin-top: -15px; transform-origin: 0% 50%; transform: rotate(0deg); display: flex; align-items: center; justify-content: flex-end; padding-right: 25px; box-sizing: border-box; color: #ffffff; font-weight: bold; font-size: 14px; text-shadow: 1px 1px 3px rgba(0,0,0,0.8);">沒中獎</div>
                        <div style="position: absolute; top: 50%; left: 50%; width: 135px; height: 30px; margin-top: -15px; transform-origin: 0% 50%; transform: rotate(135deg); display: flex; align-items: center; justify-content: flex-end; padding-right: 20px; box-sizing: border-box; color: #ffffff; font-weight: bold; font-size: 14px; text-shadow: 1px 1px 3px rgba(0,0,0,0.8);">消除卡</div>
                        <div style="position: absolute; top: 50%; left: 50%; width: 135px; height: 30px; margin-top: -15px; transform-origin: 0% 50%; transform: rotate(198deg); display: flex; align-items: center; justify-content: flex-end; padding-right: 20px; box-sizing: border-box; color: #222222; font-weight: bold; font-size: 14px;">衝刺卡</div>
                        <div style="position: absolute; top: 50%; left: 50%; width: 135px; height: 30px; margin-top: -15px; transform-origin: 0% 50%; transform: rotate(230.4deg); display: flex; align-items: center; justify-content: flex-end; padding-right: 15px; box-sizing: border-box; color: #ffffff; font-weight: bold; font-size: 14px; text-shadow: 1px 1px 3px rgba(0,0,0,0.8);">狂暴卡</div>
                        <div style="position: absolute; top: 50%; left: 50%; width: 135px; height: 30px; margin-top: -15px; transform-origin: 0% 50%; transform: rotate(257.4deg); display: flex; align-items: center; justify-content: flex-end; padding-right: 15px; box-sizing: border-box; color: #ffffff; font-weight: bold; font-size: 14px; text-shadow: 1px 1px 3px rgba(0,0,0,0.8);">神聖卡</div>
                    </div>
                    <div style="position: absolute; width: 0; height: 0; border-left: 8px solid transparent; border-right: 8px solid transparent; border-bottom: 40px solid #E53935; top: 50%; left: 50%; transform: translate(-50%, -90%); z-index: 99; filter: drop-shadow(0px 2px 4px rgba(0,0,0,0.25));"></div>
                    <div style="position: absolute; width: 22px; height: 22px; background: #FFFFFF; border-radius: 50%; border: 4px solid #E53935; top: 50%; left: 50%; transform: translate(-50%, -50%); z-index: 100; box-shadow: 0 2px 5px rgba(0,0,0,0.3);"></div>
                </div>
            </div>
            <script>setTimeout(() => {{const wheel = document.getElementById('wheel'); if (wheel) {{wheel.style.transition = 'transform {transition_speed} cubic-bezier(0.1, 0.8, 0.1, 1)'; wheel.style.transform = 'rotate({st.session_state.wheel_angle}deg)';}}}}, 50);</script>
            """
            components.html(wheel_html, height=350)
            
        with col_info:
            st.markdown("""
            <div style="background-color: #F8F9FA; padding: 20px; border-radius: 12px; border: 1px solid #E9ECEF; box-shadow: 0 4px 12px rgba(0,0,0,0.05);">
                <h3 style="margin-top: 0; color: #333333; font-size: 1.3rem;">📊 轉盤機率與道具公示表</h3>
                <ul style="list-style-type: none; padding-left: 0; margin-bottom: 0; font-size: 16px; line-height: 2.2; color: #495057;">
                    <li>• 🎯 <span style="color:#6C757D;"><b>沒中獎</b></span>：50%，再接再厲</li>
                    <li>• ❌ <span style="color:#0288D1;"><b>消除卡</b></span>：25%，可消除一個錯誤選項</li>
                    <li>• 🏃‍♂️ <span style="color:#FBC02D;"><b>衝刺卡</b></span>：10%，開局後直接加100分</li>
                    <li>• 🔥 <span style="color:#F57C00;"><b>狂暴卡</b></span>：8%，開局後直接加200分</li>
                    <li>• 👑 <span style="color:#7B1FA2;"><b>神聖卡</b></span>：7%，開局後直接加300分</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            st.write("")
            
            btn_col1, btn_col2 = st.columns(2)
            
            with btn_col1:
                if st.button("🔴 單抽 (100金幣)", use_container_width=True, key="spin_1_btn"):
                    if current_coins < 100: 
                        st.error("❌ 金幣不足 100 點！")
                    else:
                        st.session_state.is_multi_spin = False
                        update_user_data(st.session_state.player_name, coins_change=-100)
                        
                        if st.session_state.pity_count >= 5:
                            valid_pool = [p for p in prize_pool if p["type"] != "nothing"]
                            final_prize = random.choices(valid_pool, weights=[p["weight"] for p in valid_pool], k=1)[0]
                            st.session_state.pity_count = 0
                            pity_flag = True
                        else:
                            final_prize = random.choices(prize_pool, weights=[p["weight"] for p in prize_pool], k=1)[0]
                            if final_prize["type"] == "nothing": st.session_state.pity_count += 1
                            else: st.session_state.pity_count = 0
                            pity_flag = False
                        
                        target_offset = random.randint(final_prize["min_deg"], final_prize["max_deg"])
                        diff = (360 - target_offset) - (st.session_state.wheel_angle % 360)
                        if diff < 0: diff += 360
                        
                        st.session_state.old_wheel_angle = st.session_state.wheel_angle 
                        st.session_state.wheel_angle += 360 * 5 + diff
                        st.session_state.last_prize = (final_prize, pity_flag)
                        st.rerun()

            with btn_col2:
                if st.button("✨ 十連抽 (990金幣)", use_container_width=True, key="spin_10_btn"):
                    if current_coins < 990: 
                        st.error("❌ 金幣不足 990 點！")
                    else:
                        st.session_state.is_multi_spin = True
                        update_user_data(st.session_state.player_name, coins_change=-990)
                        
                        multi_results = []
                        current_angle = st.session_state.wheel_angle
                        
                        for _ in range(10):
                            if st.session_state.pity_count >= 5:
                                valid_pool = [p for p in prize_pool if p["type"] != "nothing"]
                                prize = random.choices(valid_pool, weights=[p["weight"] for p in valid_pool], k=1)[0]
                                st.session_state.pity_count = 0
                                p_flag = True
                            else:
                                prize = random.choices(prize_pool, weights=[p["weight"] for p in prize_pool], k=1)[0]
                                if prize["type"] == "nothing": st.session_state.pity_count += 1
                                else: st.session_state.pity_count = 0
                                p_flag = False
                                
                            target_offset = random.randint(prize["min_deg"], prize["max_deg"])
                            diff = (360 - target_offset) - (current_angle % 360)
                            if diff < 0: diff += 360
                            current_angle += 360 * 2 + diff
                            
                            multi_results.append((prize, p_flag, current_angle))
                            
                        st.session_state.multi_results_list = multi_results
                        st.session_state.current_multi_idx = 0
                        st.rerun()

        if st.session_state.last_prize is not None and not is_multi_spin:
            prize, pity_flag = st.session_state.last_prize
            st.session_state.last_prize = None 
            with st.spinner("🔮 命運之輪瘋狂倒數中..."): 
                time.sleep(2.1)
            st.session_state.old_wheel_angle = st.session_state.wheel_angle
            if prize["type"] == "nothing":
                st.error(f"【結果】{prize['name']} - {prize['msg']}")
            else:
                st.balloons()
                update_user_data(st.session_state.player_name, inventory_change={prize["id"]: 1})
                if pity_flag: st.success(f"💎 觸發 5 次不中終極保底機制！\n{prize['msg']}")
                else: st.success(prize["msg"])
            time.sleep(1.0)
            st.rerun()

        if st.session_state.get('multi_results_list', None) is not None:
            results = st.session_state.multi_results_list
            idx = st.session_state.current_multi_idx
            
            if idx < len(results):
                prize, p_flag, next_angle = results[idx]
                st.session_state.old_wheel_angle = st.session_state.wheel_angle
                st.session_state.wheel_angle = next_angle
                
                time.sleep(0.2) 
                st.session_state.current_multi_idx += 1
                st.rerun()
            else:
                st.balloons()
                st.markdown("### 🏆 【十連抽大獲全勝】歐氣總結算清單")
                
                inventory_updates = {}
                
                for i, (prize, p_flag, _) in enumerate(results):
                    pity_tag = " 🌟[保底機制觸發] " if p_flag else ""
                    if prize["type"] == "nothing":
                        st.markdown(f"第 {i+1} 抽：{prize['name']} ➔ <span style='color: #888;'>💨 槓龜囉！再接再厲。</span>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"第 {i+1} 抽：{prize['name']} ➔ <span style='color: #2E7D32; font-weight:bold;'>🎉 成功入庫！{pity_tag}</span>", unsafe_allow_html=True)
                        inventory_updates[prize["id"]] = inventory_updates.get(prize["id"], 0) + 1
                
                if inventory_updates:
                    update_user_data(st.session_state.player_name, inventory_change=inventory_updates)
                    
                st.session_state.multi_results_list = None
                st.session_state.is_multi_spin = False
                
                if st.button("👌 收下全部戰利品，重置轉盤！", use_container_width=True):
                    st.rerun()

elif page == "🎒 挑戰者背包":
    st.markdown('<div class="game-title">🎒 挑戰者背包與資料庫</div>', unsafe_allow_html=True)
    st.divider()
    if st.session_state.player_name == "": st.warning("🔒 請先登入帳號！")
    else:
        u_data = get_user_data(st.session_state.player_name)
        st.markdown("### 📋 道具儲藏物資庫")
        inv = u_data.get("inventory", {})
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("❌ 消除卡數量", f"{inv.get('delete_wrong', 0)} 個")
        c2.metric("🏃‍♂️ 衝刺卡數量", f"{inv.get('sprint', 0)} 個")
        c3.metric("🔥 狂暴卡數量", f"{inv.get('berserk', 0)} 個")
        c4.metric("👑 神聖卡數量", f"{inv.get('holy', 0)} 個")
        st.divider()
        st.metric("金幣總餘額", f"🪙 {u_data.get('coins', 0)}")

elif page == "🏆 榮譽排行榜":
    st.markdown('<div class="game-title">🏆 全服榮譽排行榜</div>', unsafe_allow_html=True)
    draw_leaderboard_ui()

elif page == "ℹ️ 開發者資訊":
    st.markdown('<div class="game-title">ℹ️ 開發者資訊</div>', unsafe_allow_html=True)
    st.divider()
    st.markdown("""
    <div style="background-color: #FFFDEE; border-left: 6px solid #FBC02D; padding: 22px; border-radius: 12px; box-shadow: 0 4px 10px rgba(0,0,0,0.03);">
        <p style="margin: 5px 0; font-size: 20px;">👤 <b>開發者：</b>陳宣廷</p>
        <p style="margin: 15px 0 5px 0; font-size: 20px;">✉️ <b>電子信箱：</b><a href="mailto:f54141315@gs.ncku.edu.tw" style="color: #F57F17; text-decoration: none; font-weight: bold;">f54141315@gs.ncku.edu.tw</a></p>
    </div>
    """, unsafe_allow_html=True)