from dotenv import load_dotenv
from google import genai

load_dotenv()            # read GEMINI_API_KEY from .env
client = genai.Client()  # connect to Gemini

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Say hello to Mansi in one sentence.",
)

print(response.text)