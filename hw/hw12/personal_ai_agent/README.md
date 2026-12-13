# Personal AI Agent（個人 AI 智慧助理）

這是一個以 **Python + OpenAI Responses API** 從零實作的教學型 Agent 專案。它不依賴 LangChain、AutoGen 或其他 Agent 框架，將 LLM、Prompt、Memory、Tool Calling、Agent Loop 與 Controller 分開實作。

## 功能

- 自然語言對話（OpenAI Responses API）
- SQLite 對話歷史與長期記憶
- 工具呼叫：四則運算、數值比較、讀取工作目錄中的文字檔、儲存文字檔
- 網路搜尋（使用 Responses API 的 `web_search` 工具）
- Agent Loop：模型要求工具 → Python 執行 → 工具結果回傳模型 → 繼續直到完成
- 簡易任務規劃（模型可使用 `create_plan` 工具建立步驟）
- FastAPI Web API
- 簡單網頁聊天介面
- 基本錯誤處理、工具白名單、檔案路徑限制、最大迴圈次數

> 注意：模型名稱依你的 API 帳戶權限而定。預設值由 `.env` 的 `OPENAI_MODEL` 指定，請改成你帳戶實際可用的模型 ID。模型名稱不是固定寫死的。

## 1. 環境需求

- Python 3.10 或更新版本
- OpenAI API Key
- 可連線網路

## 2. 安裝

Windows PowerShell：

```powershell
cd personal_ai_agent
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
```

macOS / Linux：

```bash
cd personal_ai_agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

編輯 `.env`：

```env
OPENAI_API_KEY=你的_API_KEY
OPENAI_MODEL=請填入帳戶可用的模型ID
DATABASE_PATH=./data/agent.db
WORKSPACE_PATH=./workspace
MAX_AGENT_TURNS=8
```

請勿把 `.env` 或 API Key 上傳到 GitHub。

## 3. 啟動命令列版本

```bash
python main.py
```

輸入 `exit` 或 `quit` 結束。輸入 `reset` 清除目前 CLI 對話上下文（不會刪除 SQLite 中的長期記憶）。

## 4. 啟動 Web 版本

```bash
uvicorn app.main:app --reload
```

瀏覽器開啟：

```text
http://127.0.0.1:8000
```

API 文件：

```text
http://127.0.0.1:8000/docs
```

## 5. API 範例

```http
POST /api/chat
Content-Type: application/json

{
  "message": "計算 12345 乘以 6789，並判斷是否大於 80000000",
  "session_id": "demo"
}
```

回應包含 `answer`、`session_id`、`tool_calls`。

## 6. 專案結構

```text
personal_ai_agent/
├── app/
│   ├── __init__.py
│   ├── agent.py          # Agent Loop / Controller
│   ├── config.py         # 環境設定
│   ├── database.py       # SQLite 對話與長期記憶
│   ├── main.py           # FastAPI
│   ├── tools.py          # 工具規格與實際執行函式
│   └── static/
│       └── index.html    # Web UI
├── tests/
│   └── test_tools.py
├── workspace/            # Agent 可讀寫的安全工作目錄
├── data/                 # SQLite 資料庫
├── .env.example
├── .gitignore
├── main.py               # CLI
└── requirements.txt
```

## 7. Agent 的核心流程

1. 使用者輸入任務。
2. Controller 讀取近期對話與相關長期記憶。
3. Responses API 接收 system prompt、對話內容與工具規格。
4. 模型可能回傳一般文字，也可能回傳 function call。
5. Python 只執行白名單中的工具，並驗證參數。
6. 將 `function_call_output` 與原始工具呼叫交回 Responses API。
7. 重複直到模型完成回答或達到 `MAX_AGENT_TURNS`。

## 8. 工具說明與安全限制

- `calculate`：四則運算。
- `compare_numbers`：比較兩個數字。
- `create_plan`：建立任務步驟清單。
- `read_file`：只允許讀取 `workspace/` 內的 UTF-8 文字檔。
- `write_file`：只允許寫入 `workspace/` 內的 UTF-8 文字檔。
- `search_web`：使用 OpenAI Responses API 內建網路搜尋工具，不會在 Python 中任意執行 shell 指令。

這是教學與個人使用的起點，不是可直接暴露在公開網路的多使用者正式服務。正式部署前應加入登入驗證、速率限制、成本控管、權限隔離、審計紀錄、CSRF/CORS 設定及更完整的輸入輸出防護。

## 9. 長期記憶

可以在對話中要求「請記住：我正在做個人 AI Agent 專案」。Agent 會呼叫 `save_memory` 將文字寫入 SQLite。之後每次新訊息會檢索最近的記憶並放入上下文。

記憶資料位於 `data/agent.db`。請自行備份；刪除資料庫會刪除本機保存的對話與記憶。

## 10. 常見問題

### `401` / API key 錯誤
確認 `.env` 中的 `OPENAI_API_KEY` 正確，且啟動程式時位於專案根目錄。

### 模型不存在或無權限
將 `OPENAI_MODEL` 改成 API 帳戶可使用的模型 ID。

### `web_search` 工具不可用
確認目前 API 帳戶、模型與 SDK 支援 Responses API 的 `web_search` 工具；若不支援，先從 `app/agent.py` 的 `tools` 清單移除 `WEB_SEARCH_TOOL`，其餘本機工具仍可使用。

### Windows 無法啟動虛擬環境
可執行：
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```
