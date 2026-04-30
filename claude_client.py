import os
import requests
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


# Tool function
def get_items():
    res = requests.get("http://localhost:8000/items")
    return res.json()


# User question
user_question = "Show me all food items"


response = client.messages.create(
    model="claude-3-5-sonnet-20240620",
    max_tokens=1000,
    tools=[
        {
            "name": "get_items",
            "description": "Get all food items from database",
            "input_schema": {
                "type": "object",
                "properties": {}
            }
        }
    ],
    messages=[
        {"role": "user", "content": user_question}
    ]
)

print(response)