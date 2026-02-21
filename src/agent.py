import os
import aiohttp
from bs4 import BeautifulSoup
from typing import AsyncGenerator, Dict, List
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from pydantic import SecretStr
import config


@tool
async def fetch_letterboxd_watchlist() -> str:
    """Fetch the user's Letterboxd watchlist."""
    if not config.LETTERBOXD_USERNAME:
        return "Letterboxd username is not configured."

    url = f"https://letterboxd.com/{config.LETTERBOXD_USERNAME}/watchlist/"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}

    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as resp:
            if resp.status != 200:
                return f"Failed to fetch watchlist. Status code: {resp.status}"

            html = await resp.text()
            soup = BeautifulSoup(html, "html.parser")

            # Letterboxd stores movie posters in div.film-poster or li.poster-container
            posters = soup.find_all("div", class_="film-poster")

            if not posters:
                return "Your watchlist is empty or could not be parsed."

            result = []
            for p in posters:
                img = p.find("img")
                if img and img.get("alt"):
                    result.append(f"- {img.get('alt')}")

            return "\n".join(result)


tools = [fetch_letterboxd_watchlist]

SYSTEM_PROMPT = "You are a helpful personal assistant. Be concise and direct. Respond in the same language the user writes to you."

# In-memory conversation history: chat_id -> list of messages
memory_store: Dict[int, List[BaseMessage]] = {}


def get_chat_history(chat_id: int) -> List[BaseMessage]:
    """Retrieve the conversation history for a given chat_id."""
    if chat_id not in memory_store:
        memory_store[chat_id] = []
    return memory_store[chat_id]


def clear_chat_history(chat_id: int) -> None:
    """Clear the conversation history for a given chat_id."""
    memory_store[chat_id] = []


def add_messages_to_history(chat_id: int, human_msg: str, ai_msg: str) -> None:
    """Add a message pair to the history and trim to MAX_HISTORY."""
    history = get_chat_history(chat_id)
    history.append(HumanMessage(content=human_msg))
    history.append(AIMessage(content=ai_msg))

    max_messages = config.MAX_HISTORY * 2
    if len(history) > max_messages:
        memory_store[chat_id] = history[-max_messages:]


# Initialize the model
model = ChatOpenAI(
    model_name=config.OPENAI_MODEL,
    temperature=config.TEMPERATURE,
    max_tokens=config.MAX_TOKENS,
    openai_api_key=SecretStr(config.OPENAI_API_KEY),
    streaming=True,
)

# Setup agent
agent = create_agent(model, tools=tools, system_prompt=SYSTEM_PROMPT)


async def stream_agent_response(chat_id: int, user_input: str) -> AsyncGenerator[str, None]:
    """Stream the agent's response for a given user input."""
    history = get_chat_history(chat_id)
    messages = history + [HumanMessage(content=user_input)]

    async for event in agent.astream_events({"messages": messages}, version="v2"):
        if event["event"] == "on_chat_model_stream":
            content = event["data"]["chunk"].content
            if content and isinstance(content, str):
                yield content
