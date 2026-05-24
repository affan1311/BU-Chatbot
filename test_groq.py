import os
import asyncio
from dotenv import load_dotenv

load_dotenv()


def safe_print(msg):
    print(msg)


async def main():
    key = os.getenv("GROQ_API_KEY")
    if not key:
        safe_print("GROQ_API_KEY is not set. Set it in your environment before running this script.")
        return

    try:
        from langchain_groq import ChatGroq
    except Exception as e:
        safe_print(f"Failed to import ChatGroq: {e}")
        safe_print("Ensure the package 'langchain_groq' is installed in your environment.")
        return

    safe_print("Instantiating ChatGroq...")
    try:
        chat = ChatGroq(temperature=0, model_name="llama-3.1-8b-instant", api_key=key)
        safe_print("ChatGroq instantiated successfully.")
    except Exception as e:
        safe_print(f"Failed to instantiate ChatGroq: {e}")
        return

    # Try a few common call methods (async/sync) to probe connectivity
    test_prompt = "Say hello in one sentence."

    # 1) async apredict / ainvoke style
    try:
        if hasattr(chat, "apredict"):
            safe_print("Calling async method 'apredict'...")
            resp = await chat.apredict(test_prompt)
            safe_print(f"apredict response: {resp}")
            return
        if hasattr(chat, "ainvoke"):
            safe_print("Calling async method 'ainvoke'...")
            resp = await chat.ainvoke(test_prompt)
            safe_print(f"ainvoke response: {resp}")
            return
    except Exception as e:
        safe_print(f"Async call failed: {e}")

    # 2) sync predict / generate
    try:
        if hasattr(chat, "predict"):
            safe_print("Calling sync method 'predict'...")
            resp = chat.predict(test_prompt)
            safe_print(f"predict response: {resp}")
            return
        if hasattr(chat, "generate"):
            safe_print("Calling sync method 'generate' with a single prompt...")
            # generate may expect an iterable
            out = chat.generate([test_prompt])
            safe_print(f"generate response: {out}")
            return
    except Exception as e:
        safe_print(f"Sync call failed: {e}")

    safe_print("No known callable method succeeded. ChatGroq instantiated but no test call was performed.")


if __name__ == "__main__":
    asyncio.run(main())
