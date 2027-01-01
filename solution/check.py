"""
閱讀順序：第 9 個，也是最後一個（上一個：.mcp.json）
這個檔做什麼：檢查 REST API 和 MCP 是不是都查得到、答案一不一樣
怎麼執行：docker compose exec cxcxc-mcp python check.py
"""

import asyncio
import os

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

API_URL = os.environ.get("API_URL", "http://cxcxc-api:8000")
MCP_URL = os.environ.get("MCP_URL", "http://localhost:8001/mcp")
API_TOKEN = os.environ.get("API_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {API_TOKEN}"} if API_TOKEN else {}


async def main() -> None:
    async with httpx2.AsyncClient(headers=HEADERS) as http:
        # 【1】從 REST API 查一筆
        api_answer = (await http.get(f"{API_URL}/signups/A001")).json()
        print("REST API：", api_answer)

        # 【2】從 MCP 列出工具，再查同一筆
        async with Client(streamable_http_client(MCP_URL, http_client=http)) as client:
            tools = await client.list_tools()
            print("MCP 工具：", [tool.name for tool in tools.tools])
            result = await client.call_tool("get_signup", {"code": "A001"})
            mcp_answer = result.structured_content
            print("MCP：", mcp_answer)

    # 【3】兩邊都呼叫 core.py，答案應該一樣
    print("兩邊一樣嗎？", "一樣" if api_answer == mcp_answer else "不一樣，請檢查")

    # 【4】選讀的 token 版才會用到：不帶 token 再試一次，應該都被擋下
    if not API_TOKEN:
        return
    async with httpx2.AsyncClient() as stranger:
        print("不帶 token，REST API 回：", (await stranger.get(f"{API_URL}/signups/A001")).status_code)
        print("不帶 token，MCP 回：", (await stranger.post(MCP_URL, json={})).status_code)


asyncio.run(main())
