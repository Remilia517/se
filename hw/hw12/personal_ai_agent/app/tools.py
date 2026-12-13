import json
import operator
from pathlib import Path
from typing import Any
from .config import WORKSPACE_PATH

OPERATIONS = {
    "add": operator.add,
    "subtract": operator.sub,
    "multiply": operator.mul,
    "divide": operator.truediv,
}

def calculate(a: float, b: float, operation: str) -> float:
    if operation not in OPERATIONS:
        raise ValueError("不支援的運算")
    if operation == "divide" and b == 0:
        raise ValueError("除數不可為 0")
    result = OPERATIONS[operation](a, b)
    return result

def compare_numbers(a: float, b: float, comparison: str) -> bool:
    checks = {
        "greater_than": a > b,
        "less_than": a < b,
        "equal": a == b,
        "greater_or_equal": a >= b,
        "less_or_equal": a <= b,
    }
    if comparison not in checks:
        raise ValueError("不支援的比較方式")
    return checks[comparison]

def create_plan(goal: str, steps: list[str]) -> dict[str, Any]:
    if not goal.strip() or not steps:
        raise ValueError("目標與步驟不可為空")
    return {"goal": goal, "steps": steps, "status": "planned"}

def _safe_path(filename: str) -> Path:
    root = WORKSPACE_PATH.resolve()
    target = (root / filename).resolve()
    if target == root or root not in target.parents:
        raise ValueError("只能存取 workspace 目錄內的檔案")
    return target

def read_file(filename: str) -> str:
    path = _safe_path(filename)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"找不到檔案：{filename}")
    if path.stat().st_size > 1_000_000:
        raise ValueError("檔案過大，限制為 1 MB")
    return path.read_text(encoding="utf-8")

def write_file(filename: str, content: str) -> str:
    path = _safe_path(filename)
    if len(content.encode("utf-8")) > 1_000_000:
        raise ValueError("內容過大，限制為 1 MB")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return f"已儲存：{filename}"

def save_memory(content: str, user_id: str = "default") -> str:
    # 實際寫入由 Agent 注入的資料庫 callback 處理
    return content

TOOL_SCHEMAS = [
    {
        "type": "function", "name": "calculate",
        "description": "執行兩個數字的四則運算。",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {"type": "number"}, "b": {"type": "number"},
                "operation": {"type": "string", "enum": ["add", "subtract", "multiply", "divide"]}
            },
            "required": ["a", "b", "operation"], "additionalProperties": False
        }, "strict": True
    },
    {
        "type": "function", "name": "compare_numbers",
        "description": "比較兩個數字。",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {"type": "number"}, "b": {"type": "number"},
                "comparison": {"type": "string", "enum": ["greater_than", "less_than", "equal", "greater_or_equal", "less_or_equal"]}
            },
            "required": ["a", "b", "comparison"], "additionalProperties": False
        }, "strict": True
    },
    {
        "type": "function", "name": "create_plan",
        "description": "將複雜任務整理成明確步驟計畫。",
        "parameters": {
            "type": "object",
            "properties": {"goal": {"type": "string"}, "steps": {"type": "array", "items": {"type": "string"}}},
            "required": ["goal", "steps"], "additionalProperties": False
        }, "strict": True
    },
    {
        "type": "function", "name": "read_file",
        "description": "讀取 workspace 目錄中的 UTF-8 文字檔。",
        "parameters": {
            "type": "object", "properties": {"filename": {"type": "string"}},
            "required": ["filename"], "additionalProperties": False
        }, "strict": True
    },
    {
        "type": "function", "name": "write_file",
        "description": "將文字內容儲存到 workspace 目錄。",
        "parameters": {
            "type": "object", "properties": {"filename": {"type": "string"}, "content": {"type": "string"}},
            "required": ["filename", "content"], "additionalProperties": False
        }, "strict": True
    },
    {
        "type": "function", "name": "save_memory",
        "description": "當使用者明確要求記住某項資訊時，保存為長期記憶。",
        "parameters": {
            "type": "object", "properties": {"content": {"type": "string"}},
            "required": ["content"], "additionalProperties": False
        }, "strict": True
    },
]

WEB_SEARCH_TOOL = {"type": "web_search"}

def build_function_map(database, user_id: str):
    def _save(content: str):
        database.save_memory(user_id, content)
        return {"saved": True, "content": content}
    return {
        "calculate": calculate,
        "compare_numbers": compare_numbers,
        "create_plan": create_plan,
        "read_file": read_file,
        "write_file": write_file,
        "save_memory": _save,
    }

def execute_tool(name: str, arguments: str, function_map: dict):
    if name not in function_map:
        raise ValueError(f"未授權的工具：{name}")
    args = json.loads(arguments or "{}")
    if not isinstance(args, dict):
        raise ValueError("工具參數必須是 JSON 物件")
    result = function_map[name](**args)
    if isinstance(result, (dict, list)):
        return json.dumps(result, ensure_ascii=False)
    return str(result)
