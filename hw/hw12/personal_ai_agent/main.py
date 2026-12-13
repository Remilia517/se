from app.agent import Agent

def main():
    agent = Agent()
    session_id = "cli-default"
    print("Personal AI Agent 已啟動。輸入 exit 離開，reset 清除目前對話上下文。")
    while True:
        try:
            message = input("\n你：").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再見！")
            break
        if not message:
            continue
        if message.lower() in {"exit", "quit"}:
            print("再見！")
            break
        if message.lower() == "reset":
            agent.reset_session(session_id)
            print("目前對話已清除。")
            continue
        try:
            result = agent.run(message, session_id=session_id)
            print("\nAI：", result["answer"])
            if result["tool_calls"]:
                print(f"（本次執行工具 {len(result['tool_calls'])} 次）")
        except Exception as exc:
            print(f"\n發生錯誤：{exc}")

if __name__ == "__main__":
    main()
