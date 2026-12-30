"""
閱讀順序：第 3 個（上一個：core.py，下一個：mcp_server.py）
這個檔做什麼：給人和程式用的入口（REST API）
怎麼讀：從【1】照順序往下讀；【3】的 token 檢查寫在 auth.py，可以先跳過
"""

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

import core
from auth import is_valid_token

# 【1】建立 API，打開 /docs 會看到自動產生的說明頁
app = FastAPI(title="報名查詢 API")

# 【2】告訴 /docs 這支 API 要帶 token，頁面上會出現 Authorize 按鈕
bearer = HTTPBearer(auto_error=False)


# 【3】檢查 token，沒帶或帶錯就回 401
def require_token(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> None:
    if credentials is None or not is_valid_token(credentials.credentials):
        raise HTTPException(status_code=401, detail="請帶正確的 token")


# 【4】確認服務有沒有活著，不需要 token
# 為什麼：這裡不會回傳任何報名資料，compose.yaml 的健康檢查也會用到
@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


# 【5】用報名編號查狀態，例如 /signups/A001
@app.get("/signups/{code}", dependencies=[Depends(require_token)])
def read_signup(code: str) -> dict:
    # 【6】查詢規則在 core.py，這裡只負責把結果變成 HTTP 回覆
    result = core.get_signup(code)
    if result is None:
        # 為什麼用 404：讓呼叫的程式分得出「查無資料」和「程式壞了」
        raise HTTPException(status_code=404, detail=f"找不到報名編號 {code}")
    return result
