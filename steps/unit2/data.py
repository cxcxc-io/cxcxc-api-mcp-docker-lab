"""
閱讀順序：第 1 個（下一個：core.py）
這個檔做什麼：到資料庫把報名資料拿出來，只負責「拿資料」
怎麼讀：從【1】照順序往下讀
"""

import os

import psycopg
from psycopg.rows import dict_row

# 【1】資料庫在哪裡、帳號密碼是什麼，都從環境變數拿
# 為什麼：同一份程式要在 Codespaces 和 EC2 執行，環境不同時只改設定，不改程式
DB_SETTINGS = {
    "host": os.environ.get("DB_HOST", "cxcxc-db"),
    "dbname": os.environ.get("DB_NAME", "signup"),
    "user": os.environ.get("DB_USER", "postgres"),
    "password": os.environ.get("DB_PASSWORD", ""),
}


# 【2】用報名編號找一筆資料，找不到就回傳 None
def find_signup(code: str) -> dict | None:
    # 【3】每次查詢才連線，with 區塊結束會自動關閉
    # 為什麼：忘記關閉的連線會一直占著資料庫，累積多了別人就連不進來
    with psycopg.connect(**DB_SETTINGS, row_factory=dict_row) as conn:
        # 【4】使用者輸入的值用 %s 帶進去，不要自己把字串接起來
        # 為什麼：自己接字串時，別人可以在編號裡夾帶 SQL 指令（SQL 注入）
        return conn.execute(
            "SELECT code, course, status, applied_on FROM signups WHERE code = %s",
            (code,),
        ).fetchone()
