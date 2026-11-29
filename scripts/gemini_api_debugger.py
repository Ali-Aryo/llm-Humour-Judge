import logging
from dotenv import load_dotenv
from google import genai
from google.genai import types

logging.basicConfig(level=logging.DEBUG)   # prints each HTTP request + status code
load_dotenv()

client = genai.Client(http_options=types.HttpOptions(
    timeout=60_000,                                         # ms
    retry_options=types.HttpRetryOptions(attempts=1),       # fail loudly instead of retrying
))

interaction = client.interactions.create(
    model="gemini-3.5-flash-lite", 
    input="Why is the sky blue?",
    )
print(interaction.output_text)