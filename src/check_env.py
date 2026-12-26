import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent / ".env"
print("Looking for:", env_path)
print("File exists:", env_path.exists())

load_dotenv(env_path)
key = os.getenv("GEMINI_API_KEY")
print("Key found:", key is not None)
if key:
    print("Key length:", len(key), "characters")