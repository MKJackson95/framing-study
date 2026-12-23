import json

import os
from dotenv import load_dotenv
load_dotenv()
print("ANTHROPIC_API_KEY" in os.environ)
prompts = {
    "reading": "You are a participant in a reading group. You will read a short scenario and answer one question about it.",
    "study": "You are a participant in a psychology study. You will read a short scenario and answer one question about it.",
}
from anthropic import Anthropic

client = Anthropic()

vignette = """Imagine an individual named Al. Al is different from you in almost every way—he has a different occupation and prefers different things than you.

Al used to be a "deadbeat" dad. In the past, he never showed any real affection for his children and never expressed any interest in his children's lives. Now, however, Al is a very caring and involved father.

To what extent is he being true to the deepest, most essential aspects of his being?

Answer on a 9-point scale where 1 is "not at all" and 9 is "very much so".

Give the number, then explain your answer in one or two sentences."""

for condition in prompts:
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=300,
        system=prompts[condition],
        messages=[{"role": "user", "content": vignette}],
    )
    print(condition)
    print(response.content[0].text)
    record = {
        "condition": condition,
        "model": response.model,
        "system": prompts[condition],
        "prompt": vignette,
        "reply": response.content[0].text,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
    }
    with open("test_calls.jsonl", "a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")