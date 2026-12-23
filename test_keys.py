import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

clients = {
    "gpt-6.3-astra": OpenAI(api_key=os.environ["OPENAI_API_KEY"]),
    "grok-4.7": OpenAI(api_key=os.environ["XAI_API_KEY"], base_url="https://api.x.ai/v1"),
}

for model in clients:
    try:
        response = clients[model].chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Reply with the word hello."}],
        )
        print(model, "works:", response.choices[0].message.content)
    except Exception as error:
        print(model, "failed:", error)