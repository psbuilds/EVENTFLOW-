from application.orchestrator import Orchestrator
async def run_cli():
    orchestrator = Orchestrator()
    user_id = "cli_user"

    print("Type anything to start. Type 'exit' to quit.\n")

    while True:
        message = input(">> ")

        if message.lower() == "exit":
            break

        result = await orchestrator.handle(user_id, message)

        if isinstance(result, dict):
            # This means graph paused
            print("\n--- PROMPT ---")
            print(result["instructions"])
            for i, idea in enumerate(result["ideas"], start=1):
                print(f"{i}. {idea}")
            print("---------------\n")
        else:
            print(result)
