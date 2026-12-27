"""Command-line milestone 2 chatbot."""

from app.llm import OllamaClient, OllamaError


SYSTEM_PROMPT = (
    "You are a beginner-friendly performance testing assistant. "
    "Explain concepts clearly and include practical examples."
)


def run_chat() -> None:
    client = OllamaClient()
    print("Performance AI Assistant (type 'exit' to quit)")
    print(f"Using Ollama model: {client.model}")

    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue

        try:
            answer = client.generate(question, system=SYSTEM_PROMPT)
            print(f"\nAssistant: {answer}")
        except (OllamaError, ValueError) as exc:
            print(f"\nError: {exc}")


if __name__ == "__main__":
    run_chat()
