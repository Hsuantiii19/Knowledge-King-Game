import os
import json
import hashlib

USER_FILE = "users.json"

def load_users():
    """安全讀取所有挑戰者資料"""
    if not os.path.exists(USER_FILE):
        return {}
    try:
        with open(USER_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_users_to_file(users):
    """將所有挑戰者資料安全寫入 JSON 檔案"""
    try:
        with open(USER_FILE, "w", encoding="utf-8") as f:
            json.dump(users, f, ensure_ascii=False, indent=4)
        return True
    except Exception:
        return False

def hash_password(password):
    """對密碼進行 SHA-256 加密（提升資料安全性）"""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def check_username_exists(username):
    """檢查帳號名字是否已被註冊"""
    users = load_users()
    return username in users

def save_user(username, password):
    """註冊新挑戰者（恢復初始化贈送 1000 金幣！）"""
    users = load_users()
    if username in users:
        return False
    
    # 🌟 初始化新玩家結構：此處已改回註冊即送 1000 金幣
    users[username] = {
        "username": username,
        "display_name": username,
        "password": hash_password(password),
        "coins": 1000,               # 🎁 註冊福利 1000 金幣回歸！
        "total_score": 0,           
        "avatar_style": "avataaars", 
        "avatar_seed": username,     
        "inventory": {               
            "delete_wrong": 0,       
            "sprint": 0,             
            "berserk": 0,            
            "holy": 0                
        }
    }
    return save_users_to_file(users)

def verify_user(username, password):
    """
    驗證挑戰者帳號與密碼是否正確
    （加入超強雙重複合驗證機制，明文、加密皆可通，防卡死）
    """
    users = load_users()
    if username not in users:
        return "USER_NOT_FOUND"
    
    db_password = users[username]["password"]
    input_hashed = hash_password(password)
    
    # 狀況 A：與加密後的密碼相符
    if db_password == input_hashed:
        return "SUCCESS"
        
    # 狀況 B：與明文密碼直接相符（防範因手動改 JSON 產生的落差）
    if db_password == password:
        # 自動幫忙更新為加密後的密碼，修正後台安全性
        users[username]["password"] = input_hashed
        save_users_to_file(users)
        return "SUCCESS"
        
    return "WRONG_PASSWORD"

def get_user_data(username):
    """獲取指定挑戰者的完整資料字典（附帶安全防呆預設值）"""
    users = load_users()
    if username not in users:
        return {}
    
    user_info = users[username]
    if "coins" not in user_info: user_info["coins"] = 0
    if "total_score" not in user_info: user_info["total_score"] = 0
    if "avatar_style" not in user_info: user_info["avatar_style"] = "avataaars"
    if "avatar_seed" not in user_info: user_info["avatar_seed"] = username
    if "inventory" not in user_info:
        user_info["inventory"] = {"delete_wrong": 0, "sprint": 0, "berserk": 0, "holy": 0}
        
    return user_info

def update_user_data(username, coins_change=0, total_score=None, avatar_style=None, avatar_seed=None, inventory_change=None, password_change=None):
    """通用型安全更新挑戰者資料函式"""
    users = load_users()
    if username not in users:
        return False
        
    if coins_change != 0:
        users[username]["coins"] = max(0, users[username].get("coins", 0) + coins_change)
        
    if total_score is not None:
        users[username]["total_score"] = total_score
        
    if avatar_style is not None:
        users[username]["avatar_style"] = avatar_style
    if avatar_seed is not None:
        users[username]["avatar_seed"] = avatar_seed
        
    if inventory_change is not None:
        if "inventory" not in users[username]:
            users[username]["inventory"] = {"delete_wrong": 0, "sprint": 0, "berserk": 0, "holy": 0}
        for item_id, qty in inventory_change.items():
            users[username]["inventory"][item_id] = max(0, users[username]["inventory"].get(item_id, 0) + qty)
            
    if password_change is not None:
        users[username]["password"] = hash_password(password_change)
        
    return save_users_to_file(users)