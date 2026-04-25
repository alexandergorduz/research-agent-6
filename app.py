from langgraph.types import Command
from langchain_core.messages import HumanMessage

from config import RECURSION_LIMIT
from agents.supervisor.agent import supervisor




def main():

    thread_id = input("\n🧵 Enter thread ID: ").strip()

    config = {
        "configurable": {
            "thread_id": thread_id
        },
        "recursion_limit": RECURSION_LIMIT
    }

    print("\n" + "=" * 60)
    print("🤖 Multi-Agent Research System")
    print("=" * 60)

    while True:

        snapshot = supervisor.get_state(config)

        if snapshot.interrupts:

            interrupts = snapshot.interrupts

            decisions = []

            print("\n" + "=" * 60)
            print("⏸ ACTION REQUIRES APPROVAL")
            print("=" * 60)

            for interrupt in interrupts:

                value = interrupt.value

                action_requests = value.get("action_requests", [])

                for i, action in enumerate(action_requests, 1):

                    tool_name = action.get("name", "unknown_tool")
                    tool_args = action.get("args", {})

                    print(f"\n🔧 Action #{i}")
                    print(f"Tool: {tool_name}")

                    if tool_name == "write_report":

                        content = tool_args.get("content", "")

                        print("\n📄 Report preview:\n")
                        print(content[:1000])

                        if len(content) > 1000:
                            print("\n... [truncated]")

                    else:
                        print(f"Args: {tool_args}")

                    while True:

                        decision = input("\n👉 Choose (approve / edit / reject): ").strip().lower()

                        if decision == "approve":
                            decisions.append({"type": "approve"})
                            break

                        elif decision == "edit":
                            feedback = input("✏️ Enter feedback: ").strip()
                            decisions.append({"type": "edit", "edited_action": {"feedback": feedback}})
                            break

                        elif decision == "reject":
                            reason = input("❌ Enter reject reason: ").strip()
                            decisions.append({"type": "reject", "reason": reason})
                            break

                        else:
                            print("⚠ Invalid input. Try again.")

            print("\n" + "=" * 60)
            print("🤖 Supervisor response:")
            print("=" * 60)

            for message, metadata in supervisor.stream(Command(resume={"decisions": decisions}), config, stream_mode="messages"):

                if metadata.get("langgraph_node") != "model":
                    continue

                content = getattr(message, "content", None)

                if isinstance(content, str) and content:
                    print(content, end="", flush=True)

            print("\n")

            continue

        user_input = input("\n💬 You: ").strip()

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("\n👋 Goodbye!")
            break

        if not user_input:
            continue

        print("\n" + "=" * 60)
        print("🤖 Agent:")
        print("=" * 60)

        for message, metadata in supervisor.stream({"messages": [HumanMessage(content=user_input)]}, config, stream_mode="messages"):

            if metadata.get("langgraph_node") != "model":
                continue

            content = getattr(message, "content", None)

            if isinstance(content, str) and content:
                print(content, end="", flush=True)

        print("\n")



if __name__ == "__main__":

    main()