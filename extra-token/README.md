# 選讀：替服務加上 token

主線做完，想知道正式上線前要怎麼擋人，再來看這裡。不做這一段，不影響前面的練習。

主線的服務沒有驗證，知道網址的人都查得到，所以只能放假資料，練習完就要把主機清掉。這裡的版本加上通行碼：沒帶或帶錯回 401，帶對才查得到。

| 檔案 | 改了什麼 |
|---|---|
| `auth.py` | 新增。檢查 token，兩個入口共用 |
| `api.py` | 查詢前先檢查 token |
| `mcp_server.py` | 每個請求先經過 token 檢查 |
| `compose.yaml` | 從 `.env` 帶入 `API_TOKEN` |
| `.mcp.json` | 連線時在標頭帶 token，只寫變數名稱 |

## 在 Codespaces 試一次

會蓋掉同名的檔案，先 `git commit` 再做。

```
cp extra-token/*.py extra-token/compose.yaml .
echo "API_TOKEN=$(openssl rand -hex 16)" >> .env
docker compose up -d --build
docker compose exec cxcxc-mcp python check.py
```

最後兩行顯示 401，代表沒帶 token 的人進不來。

## 讓 AI 帶 token 連到主機

1. 主機的 `.env` 加上同一個 `API_TOKEN`，換成新的映像檔再啟動。
2. 到 GitHub → Settings → Codespaces → New secret，名稱 `API_TOKEN`，選自己的 repo。
3. 執行 `cp extra-token/.mcp.json .`，把 IP 換成自己的主機。
4. 重新啟動 Codespace，AI 工具才讀得到密鑰。

token 不要寫進程式、映像檔或 `.mcp.json`，也不要貼進對話。`http://` 傳送時沒有加密，正式上線還要加上 HTTPS。
