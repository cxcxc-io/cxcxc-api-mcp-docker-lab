"""
閱讀順序：第 1 個（下一個：core.py）
這個檔做什麼：存放報名資料，只負責「拿資料」
怎麼讀：從【1】照順序往下讀
"""

from datetime import date

# 【1】練習用的假資料，不是真實學員
# 為什麼先寫在程式裡：先把查詢做通，之後資料變多再換成資料庫
SIGNUPS = {
    "A001": {"code": "A001", "course": "Python 入門班", "status": "已錄取", "applied_on": date(2030, 1, 5)},
    "A002": {"code": "A002", "course": "Python 入門班", "status": "候補", "applied_on": date(2030, 1, 6)},
    "B001": {"code": "B001", "course": "雲端架構班", "status": "已錄取", "applied_on": date(2030, 1, 5)},
}


# 【2】用報名編號找一筆資料，找不到就回傳 None
def find_signup(code: str) -> dict | None:
    return SIGNUPS.get(code)
