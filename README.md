# cxcxc-api-mcp-docker-lab

雲育鏈課程「讓別人和 AI 都能用你寫的程式：Python × Docker × MCP」的練習環境。

這是一支報名查詢程式：查詢規則只寫一份，REST API 給人和程式用，MCP 給 AI 用，再用 Docker Compose 一次開起整套服務。

## 開始

1. 按右上角 **Use this template** → **Create a new repository**，可見度選 **Public**，建立你自己的 repo。
2. 在你的 repo 按 **Code** → **Codespaces** → **Create codespace on main**。
3. 第一次打開會問「您是否信任此資料夾中檔案的作者？」，按 **信任資料並繼續**，終端機才能使用。
4. 跟著影片，每個單元先用一行指令把那個單元的檔案帶進來，數字換成單元編號：

```
cp -r steps/unit0/. .
```

程式不用自己打。你要動手的是把它們組成一套服務：開起來、接起來、搬上雲端、驗證。單元 1 沒有新檔案，不用執行。

帶檔案進來會蓋掉同名的檔案。做過實作題、改過程式的人，先 `git commit`，再帶進來，之後把自己的修改加回去。

## 一開始有什麼

| 檔案 | 用途 |
|---|---|
| `steps/` | 每個單元要加或要換的檔案 |
| `prompts.md` | 每個單元可以貼給 AI 的 prompt 和對照重點 |
| `data.py` | 三筆假的報名資料，從這裡開始讀 |
| `requirements.txt` | 要安裝的套件 |
| `init.sql`、`pgadmin/` | 單元 3 用到：自動匯入假資料、pgAdmin 的連線設定 |
| `check.py` | 單元 4 用到：檢查兩個入口的答案是否一樣 |
| `solution/` | 全部做完的樣子，卡住時對照用 |

## 想直接看完整版

在專案最外層執行，會蓋掉你自己寫的檔案：

```
cp solution/*.py solution/Dockerfile solution/compose.yaml solution/requirements.txt solution/.mcp.json .
cp solution/.env.example .env
docker compose up -d --build
docker compose exec cxcxc-mcp python check.py
```

| 服務 | 做什麼 | 怎麼打開 |
|---|---|---|
| `cxcxc-api` | REST API，給人和程式用 | 8000 埠，網址後面加 `/docs` |
| `cxcxc-mcp` | MCP，給 AI 用 | 8001 埠，由 AI 工具連線，不用瀏覽器開 |
| `cxcxc-pgadmin` | 用網頁查看和修改資料，免登入 | 5050 埠 |
| `cxcxc-db` | 存報名資料，第一次啟動就自動匯入假資料 | 不對外開放 |

## 從哪裡開始讀程式

全部做完之後，照這個順序讀。每個檔案開頭會寫它是第幾個、下一個接哪裡；檔案裡的【1】【2】【3】是閱讀步驟，註解說明為什麼這樣寫。

| 順序 | 檔案 | 負責什麼 |
|---|---|---|
| 1 | `data.py` | 到資料庫拿報名資料 |
| 2 | `core.py` | 查詢規則，只寫這一份 |
| 3 | `api.py` | 給人和程式用的入口 |
| 4 | `mcp_server.py` | 給 AI 用的入口 |
| 5 | `auth.py` | 檢查 token，兩個入口共用 |
| 6 | `Dockerfile` | 怎麼打包成映像檔 |
| 7 | `init.sql` | 建立資料表、匯入假資料 |
| 8 | `compose.yaml` | 怎麼一次開起整套服務 |
| 9 | `.mcp.json` | AI 工具怎麼連上來（說明在下面） |
| 10 | `check.py` | 檢查兩個入口的答案是否一樣 |

一次查詢會這樣走：

```
人、程式 → api.py ─────┐
                       ├→ core.py → data.py → 資料庫
AI ─────→ mcp_server.py ┘
```

## .mcp.json 說明

`.mcp.json` 是 JSON，不能寫註解，所以說明放在這裡。

| 欄位 | 意思 |
|---|---|
| `mcpServers` | 這個專案有哪些 MCP 伺服器 |
| `cxcxc-signup` | 伺服器的名字，自己取 |
| `type` | 連線方式。`stdio` 是在同一台電腦直接啟動，`http` 是透過網路 |
| `command`、`args` | 用什麼指令啟動：在 `cxcxc-mcp` 容器裡執行 `mcp_server.py stdio` |

服務要先用 `docker compose up -d` 開起來，AI 工具才連得上。AI 有沒有真的查過，看 `logs/mcp.log`。

服務放上 EC2 之後，改用網址連線，在 `mcpServers` 裡加上這一段：

```json
"cxcxc-signup-ec2": {
  "type": "http",
  "url": "http://你的EC2公開IP:8001/mcp",
  "headers": { "Authorization": "Bearer ${API_TOKEN}" }
}
```

`${API_TOKEN}` 會從環境變數讀取，不要把 token 直接寫進這個檔案。

和別組交換服務時，兩組的 MCP 不能同名，不然 AI 會找不到別組的工具。在主機的 `.env` 加一行，換成自己的組名，再重新啟動：

```
MCP_NAME=group-b-signup
```

## 常用指令

| 想做的事 | 指令 |
|---|---|
| 看服務狀態 | `docker compose ps` |
| 看某個服務的訊息 | `docker compose logs cxcxc-api` |
| 改了程式，重新打包並啟動 | `docker compose up -d --build` |
| 收掉服務，資料保留 | `docker compose down` |
| 收掉服務，資料也清掉重來 | `docker compose down -v` |

## 正式環境不要這樣做

這個環境是為了方便學習，下面幾件事不要照搬到正式環境：

- pgAdmin 免登入：任何人連得到就能改資料。正式環境要設密碼，也不要對外開放。
- 用 `http://` 傳 token：傳送過程沒有加密。正式環境要用 HTTPS。
- `.env.example` 的密碼和 `solution/.env.example` 的 token 是公開的：放上 EC2 前，請把 `API_TOKEN` 換成自己產生的。

裡面的報名資料都是假的，請不要放進真實的個人資料。用完 EC2 記得終止，才不會繼續計費。
