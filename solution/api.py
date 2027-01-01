"""
閱讀順序：第 3 個（上一個：core.py，下一個：mcp_server.py）
這個檔做什麼：給人和程式用的入口（REST API）
怎麼讀：從【1】照順序往下讀
"""

from fastapi import FastAPI, HTTPException

import core

# 【1】建立 API，打開 /docs 會看到自動產生的說明頁
app = FastAPI(title="報名查詢 API")


# 【2】確認服務有沒有活著
# 為什麼：不用查資料，就能知道程式有沒有正常執行
@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


# 【3】用報名編號查狀態，例如 /signups/A001
@app.get("/signups/{code}")
def read_signup(code: str) -> dict:
    # 【4】查詢規則在 core.py，這裡只負責把結果變成 HTTP 回覆
    result = core.get_signup(code)
    if result is None:
        # 為什麼用 404：讓呼叫的程式分得出「查無資料」和「程式壞了」
        raise HTTPException(status_code=404, detail=f"找不到報名編號 {code}")
    return result
