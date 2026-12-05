from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

#load the API KEY
GROQ_API_KEY = os.getenv('GROQ_API_KEY')

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing. Check your .env file.")


#create the groq client
client = Groq(api_key=GROQ_API_KEY)

#select the model
MODEL_NAME = "openai/gpt-oss-20b"