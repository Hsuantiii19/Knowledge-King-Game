import streamlit as st
import json
import os

LEADERBOARD_FILE = "leaderboard.json"

def load_leaderboard():
    if os.path.exists(LEADERBOARD_FILE):
        try:
            with open(LEADERBOARD_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []
    return []

def save_to_leaderboard(name, score):
    leaderboard = load_leaderboard()
    if name.strip():
        leaderboard.append({"name": name, "score": score, "is_current": True})
        
    leaderboard = sorted(leaderboard, key=lambda x: x["score"], reverse=True)
    rank = -1
    for i, entry in enumerate(leaderboard):
        if entry.get("is_current"):
            rank = i + 1
            del entry["is_current"]
            break
            
    with open(LEADERBOARD_FILE, "w", encoding="utf-8") as f:
        json.dump(leaderboard[:1000], f, ensure_ascii=False, indent=4)
    return rank

def draw_leaderboard_ui(current_name="", current_rank=-1, current_score=0):
    st.markdown("### 🏆 頂尖對決：全服前五名")
    board = load_leaderboard()
    if not board:
        st.info("目前還沒有挑戰紀錄，快來搶下第一個黃金席位！")
        return
        
    top_5_board = board[:5]
    for i, entry in enumerate(top_5_board):
        medal = "🥇" if i == 0 else "🥈" if i == 1 else "🥉" if i == 2 else "🏅"
        if i + 1 == current_rank and entry["name"] == current_name and entry["score"] == current_score:
            st.markdown(
                f"<div style='background-color: #E8F5E9; padding: 14px; border-radius: 12px; border-left: 6px solid #4CAF50; margin: 10px 0;'> "
                f"<h4 style='margin:0; color:#2E7D32;'>✨ {medal} <b>第 {i+1} 名 (你剛剛的紀錄)</b>： <code>{entry['name']}</code> — <b>{entry['score']} 分</b> 🔥</h4>"
                f"</div>", unsafe_allow_html=True
            )
        else:
            st.markdown(f"##### {medal} **第 {i+1} 名**： `{entry['name']}` ——— **{entry['score']} 分**")
            
    if len(board) > 5:
        st.markdown("<div style='text-align: center; color: #aaa; font-size: 20px; font-weight: bold;'>⋮</div>", unsafe_allow_html=True)
        if current_rank > 5:
            for idx in range(current_rank - 2, current_rank):
                if 0 <= idx < len(board):
                    entry = board[idx]
                    r = idx + 1
                    if r == current_rank and entry["name"] == current_name and entry["score"] == current_score:
                        st.markdown(
                            f"<div style='background-color: #FFF3E0; padding: 14px; border-radius: 12px; border-left: 6px solid #FF9800; margin: 10px 0;'> "
                            f"<h4 style='margin:0; color:#E65100;'>🏃 <b>第 {r} 名 (你剛剛的紀錄)</b>： <code>{entry['name']}</code> — <b>{entry['score']} 分</b> 🔥</h4>"
                            f"</div>", unsafe_allow_html=True
                        )
                    else:
                        st.markdown(f"##### 🏅 **第 {r} 名**： `{entry['name']}` ——— **{entry['score']} 分**")
        else:
            st.caption(f"💡 後續還有 {len(board) - 5} 位挑戰者正在激烈廝殺中...")