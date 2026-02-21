import asyncio
import os
from dotenv import load_dotenv
load_dotenv()
os.environ["OPENAI_MODEL"] = "gpt-4o"
from src.agent import stream_agent_response

async def main():
    async for chunk in stream_agent_response(123, "Hello, who are you?"):
        print(chunk, end="", flush=True)
    print()

asyncio.run(main())
