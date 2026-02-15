from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from backend.config.settings import (
    GROQ_MODEL,
    TEMPERATURE,
    MAX_TOKENS,
    TIMEOUT_SECONDS
)

def get_llm():
    return ChatGroq(
        model=GROQ_MODEL,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
        timeout=TIMEOUT_SECONDS
    )
