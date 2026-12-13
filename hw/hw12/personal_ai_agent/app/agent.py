import json
from openai import OpenAI
from .config import API_KEY, MODEL, MAX_AGENT_TURNS
from .database import Database
from .tools import TOOL_SCHEMAS, WEB_SEARCH_TOOL, build_function_map, execute_tool

SYSTEM_PROMPT = """你是一個可靠的個人 AI 智慧助理，使用繁體中文回答。
目標：理解使用者任務，必要時規劃步驟並使用工具完成任務。
規則：
1. 不確定的資訊不可捏造；網路搜尋結果需清楚說明來源內容與不確定性。
2. 計算應使用 calculate，不要憑空猜測數值。
3. 需要比較數值時使用 compare_numbers。
4. 複雜任務可先使用 create_plan，再依序執行。
5. 只有使用者明確要求「記住」時，才呼叫 save_memory。
6. 讀寫檔案只能使用 workspace 內的檔案工具；不得嘗試存取其他路徑。
7. 不可宣稱已完成未實際執行的操作。
8. 工具回傳錯誤時，解釋錯誤並嘗試安全替代方案。
9. 最後以清楚、精簡的繁體中文整理結果。
"""

class Agent:
    def __init__(self, database: Database | None = None, client=None):
        self.database = database or Database()
        if client is not None:
            self.client = client
        else:
            if not API_KEY:
                raise RuntimeError("尚未設定 OPENAI_API_KEY。請複製 .env.example 為 .env 並填入 API Key。")
            self.client = OpenAI(api_key=API_KEY)

    def reset_session(self, session_id: str):
        self.database.clear_session(session_id)

    def run(self, message: str, session_id: str = "default", user_id: str = "default") -> dict:
        if not message.strip():
            raise ValueError("訊息不可為空")

        history = self.database.get_recent_messages(session_id)
        memories = self.database.get_memories(user_id)
        memory_text = "\n".join(f"- {m}" for m in memories) if memories else "目前沒有已保存的長期記憶。"
        instructions = SYSTEM_PROMPT + "\n\n相關長期記憶：\n" + memory_text

        input_items = []
        for item in history:
            input_items.append({"role": item["role"], "content": item["content"]})
        input_items.append({"role": "user", "content": message})

        function_map = build_function_map(self.database, user_id)
        tools = [*TOOL_SCHEMAS, WEB_SEARCH_TOOL]
        tool_log = []
        response = self.client.responses.create(
            model=MODEL,
            instructions=instructions,
            input=input_items,
            tools=tools,
        )

        for _ in range(MAX_AGENT_TURNS):
            function_calls = [item for item in response.output if getattr(item, "type", None) == "function_call"]
            if not function_calls:
                answer = response.output_text or "模型沒有產生文字回答。"
                self.database.add_message(session_id, "user", message)
                self.database.add_message(session_id, "assistant", answer)
                return {"answer": answer, "tool_calls": tool_log, "session_id": session_id}

            outputs = []
            for call in function_calls:
                try:
                    result = execute_tool(call.name, call.arguments, function_map)
                    tool_log.append({"tool": call.name, "arguments": call.arguments, "result": result})
                except Exception as exc:
                    result = json.dumps({"error": str(exc)}, ensure_ascii=False)
                    tool_log.append({"tool": call.name, "arguments": call.arguments, "error": str(exc)})
                outputs.append({
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": result,
                })

            response = self.client.responses.create(
                model=MODEL,
                instructions=instructions,
                previous_response_id=response.id,
                input=outputs,
                tools=tools,
            )

        answer = (response.output_text or "已達到 Agent 最大執行輪數，請縮小任務或提高 MAX_AGENT_TURNS。")
        self.database.add_message(session_id, "user", message)
        self.database.add_message(session_id, "assistant", answer)
        return {"answer": answer, "tool_calls": tool_log, "session_id": session_id}
