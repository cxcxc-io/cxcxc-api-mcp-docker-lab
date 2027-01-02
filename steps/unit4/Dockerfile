# 閱讀順序：第 5 個（上一個：mcp_server.py，下一個：init.sql）
# 這個檔做什麼：把 Python、套件和程式打包成一個映像檔，REST API 和 MCP 共用

# 【1】從已經裝好 Python 3.12 的映像檔開始
# 為什麼寫明版本：每個人打包出來的 Python 版本才會一樣
FROM python:3.12-slim

# 【2】之後的動作都在容器裡的 /app 進行
WORKDIR /app

# 【3】先只複製套件清單並安裝
# 為什麼不一次全部複製：程式常改、套件不常改，分開後只改程式就不用重裝套件
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 【4】再複製程式，放紀錄的資料夾也先建好
COPY *.py .
RUN mkdir -p logs

# 【5】容器啟動時預設執行 REST API
# 為什麼是 0.0.0.0：寫 127.0.0.1 的話，只有容器自己連得到
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
