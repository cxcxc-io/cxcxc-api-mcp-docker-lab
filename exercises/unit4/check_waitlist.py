"""
單元 4 實作題的驗收程式
這個檔做什麼：用同一門課，從 REST API 和 MCP 各查一次候補人數，看答案一不一樣
怎麼執行：docker compose exec cxcxc-mcp python check_waitlist.py
"""

import asyncio
import json

import httpx2
from mcp import Client

COURSE = "Python 入門班"


async def main() -> None:
    # 【1】從 REST API 查候補人數
    async with httpx2.AsyncClient() as http:
        api_answer = (await http.get(f"http://cxcxc-api:8000/waitlist/{COURSE}")).json()
    print("REST API：", api_answer)

    # 【2】從 MCP 列出工具，應該有兩個，再查同一門課
    async with Client("http://localhost:8001/mcp") as client:
        tools = await client.list_tools()
        print("MCP 工具：", [tool.name for tool in tools.tools])
        result = await client.call_tool("count_waitlist", {"course": COURSE})
        # 工具執行失敗時，內容是錯誤訊息，不是答案，先印出來看
        if result.is_error:
            print("MCP 工具執行失敗：", result.content[0].text)
            mcp_answer = None
        else:
            # 為什麼讀文字內容：不管回傳型別怎麼寫，答案都會放在這裡
            mcp_answer = json.loads(result.content[0].text)
    print("MCP：", mcp_answer)

    # 【3】規則只寫在 core.py 一次，兩邊的答案就會一樣
    print("兩邊一樣嗎？", "一樣" if api_answer == mcp_answer else "不一樣，請檢查")


asyncio.run(main())
