"""
選讀：token 版才有的檔案，先讀這個，再看 api.py 和 mcp_server.py 怎麼用它
這個檔做什麼：檢查 token，REST API 和 MCP 共用
怎麼讀：先讀【1】【2】，知道怎麼判斷 token；【3】之後是 MCP 用的門口檢查
"""

import hmac
import os

from starlette.responses import JSONResponse

# 【1】正確的 token 從環境變數拿
# 為什麼：寫在程式裡會跟著推上 GitHub，等於公開；放環境變數，外洩時也只要換設定
API_TOKEN = os.environ.get("API_TOKEN", "")


# 【2】判斷對方帶來的 token 對不對
def is_valid_token(token: str) -> bool:
    # 為什麼先檢查 API_TOKEN：忘記設定時一律擋下，不能變成誰都能進來
    # 為什麼用 compare_digest：不管錯在第幾個字，比對時間都一樣，別人無法靠時間猜出 token
    return bool(API_TOKEN) and hmac.compare_digest(token.encode(), API_TOKEN.encode())


# 【3】MCP 的門口檢查：每個請求先經過這裡，通過才交給後面的 MCP 伺服器
class TokenGuard:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        # 【4】只檢查 HTTP 請求，伺服器自己的啟動、關閉訊息直接放行
        if scope["type"] == "http":
            headers = dict(scope["headers"])
            # 【5】標頭長這樣：Authorization: Bearer 你的token
            kind, _, token = headers.get(b"authorization", b"").decode("latin-1").partition(" ")
            if kind.lower() != "bearer" or not is_valid_token(token):
                await JSONResponse({"detail": "請帶正確的 token"}, status_code=401)(scope, receive, send)
                return
        await self.app(scope, receive, send)
