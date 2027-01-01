"""
選讀：加上 token 檢查的 mcp_server.py，和原本的對照著看
這個檔做什麼：給 AI 用的入口（MCP 伺服器）
怎麼讀：從【1】照順序往下讀，可以和 api.py 對照，兩邊都呼叫 core.get_signup

注意：這個檔不能取名 mcp.py，會和 MCP 的套件撞名
"""

import logging
import os
import sys

import uvicorn
from mcp.server import MCPServer

import core
from auth import TokenGuard

# 【1】每次 AI 呼叫工具，都留下一筆紀錄在 logs/mcp.log，只記時分秒
# 為什麼：AI 的回答看起來合理，不代表它真的查過，有紀錄才能確認
# 為什麼不用 print：stdio 模式靠標準輸出和 AI 工具傳訊息，print 會混進去
# 伺服器的名字從環境變數拿，寫進每一行紀錄，核對時看得出是哪一組
NAME = os.environ.get("MCP_NAME", "cxcxc-signup")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.FileHandler("logs/mcp.log", encoding="utf-8"), logging.StreamHandler(sys.stderr)],
)
log = logging.getLogger(NAME)
# 為什麼：MCP 套件每次連線也會寫一行，關掉之後，最後一行就是最近一次查詢
logging.getLogger("mcp").setLevel(logging.WARNING)

# 【2】建立 MCP 伺服器
# 注意：AI 工具分辨是哪一台，看的是 .mcp.json 裡的名字，兩邊寫一樣比較好核對
mcp = MCPServer(NAME)


# 【3】把查詢功能變成 AI 可以用的工具
# 為什麼說明要寫清楚：AI 是讀下面這段文字，決定什麼時候用、要帶什麼參數
@mcp.tool()
def get_signup(code: str) -> dict[str, str]:
    """用報名編號查詢課程報名狀態。使用者問「錄取了嗎」「報名狀態」時使用。code 是報名編號，例如 A001。"""
    # 【4】和 api.py 一樣，規則交給 core.py
    result = core.get_signup(code)
    log.info("工具 get_signup 被呼叫：code=%s，結果=%s", code, result["status"] if result else "查無資料")
    if result is None:
        return {"code": code, "message": "找不到這個報名編號"}
    return result


# 【5】同一個工具，兩種連線方式
if __name__ == "__main__":
    if "stdio" in sys.argv:
        # 【6】stdio：AI 工具在同一台電腦直接啟動這支程式，不經過網路
        mcp.run()
    else:
        # 【7】Streamable HTTP：AI 工具透過網路連進來，網址是 /mcp
        # 為什麼包一層 TokenGuard：放上網路後任何人都連得到，要先檢查 token
        app = mcp.streamable_http_app(host="0.0.0.0")
        uvicorn.run(TokenGuard(app), host="0.0.0.0", port=8001)
