"""
閱讀順序：第 2 個（上一個：data.py，下一個：api.py）
這個檔做什麼：查報名狀態的規則，REST API 和 MCP 都呼叫這裡
怎麼讀：從【1】照順序往下讀
"""

from data import find_signup


# 【1】查詢規則只寫在這裡一次
# 為什麼：人和 AI 查到的答案要一樣，以後改規則也只改一個地方
def get_signup(code: str) -> dict | None:
    # 【2】先整理輸入，再去查
    # 為什麼：使用者可能打成「 a001」，整理成「A001」才找得到
    clean_code = code.strip().upper()

    # 【3】請 data.py 拿資料，這裡不用知道資料存在哪裡
    row = find_signup(clean_code)
    if row is None:
        return None

    # 【4】決定要給別人看哪些欄位
    # 為什麼：資料表以後可能多出不該公開的欄位，明確列出來才不會跟著流出去
    return {
        "code": row["code"],
        "course": row["course"],
        "status": row["status"],
        "applied_on": row["applied_on"].isoformat(),
    }
