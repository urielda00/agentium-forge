import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY is missing in .env file.")

# Global Paths
TARGET_DIR = os.path.abspath(os.environ.get("TARGET_PATH", "../agentium"))
STAGING_DIR = os.path.join(TARGET_DIR, ".staged")
MANAGER_PASSWORD = os.getenv("MANAGER_PASSWORD", "admin123")

# LLM Initialization
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)