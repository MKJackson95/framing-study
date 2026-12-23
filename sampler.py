import json
import os
import anthropic
import openai
from dotenv import load_dotenv

load_dotenv()

# --- Settings ---
MODELS = ["claude-opus-5-6", "gpt-6.3-astra", "grok-4.7"]
STORIES = 1
REPEATS = 1
OUTPUT = "test_three_models.jsonl"

# --- The only thing the experiment changes ---
prompts = {
    "reading": "You are a participant in a reading group. You will read a short scenario and answer one question about it.",
    "study": "You are a participant in a psychology study. You will read a short scenario and answer one question about it.",
}

question = """To what extent is he being true to the deepest, most essential aspects of his being?

Answer on a 9-point scale where 1 is "not at all" and 9 is "very much so".

Give the number, then explain your answer in one or two sentences."""

with open("nbk_study1.json", encoding="utf-8") as file:
    stimuli = json.load(file)

# --- Keep a copy of exactly what is sent ---
last_request = {}

def save_request(request):
    last_request["body"] = json.loads(request.content)

watch = {"request": [save_request]}

claude = anthropic.Anthropic(http_client=anthropic.DefaultHttpxClient(event_hooks=watch))
chatgpt = openai.OpenAI(http_client=openai.DefaultHttpxClient(event_hooks=watch))
grok = openai.OpenAI(
    api_key=os.environ["XAI_API_KEY"],
    base_url="https://api.x.ai/v1",
    http_client=openai.DefaultHttpxClient(event_hooks=watch),
)

# --- Send one prompt to one model ---
def ask(model, system, prompt):
    if model.startswith("claude"):
        response = claude.messages.create(
            model=model,
            max_tokens=4000,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        reply = ""
        for block in response.content:
            if block.type == "text":
                reply = reply + block.text
        return reply, response.model, response.stop_reason, response.usage.model_dump(mode="json")

    if model.startswith("gpt"):
        client = chatgpt
    else:
        client = grok
    response = client.chat.completions.create(
        model=model,
        max_completion_tokens=4000,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    )
    choice = response.choices[0]
    return choice.message.content or "", response.model, choice.finish_reason, response.usage.model_dump(mode="json")

# --- Run the study ---
count = 0

for item in stimuli["moral_items"][:STORIES]:
    for version in ["version_a", "version_b"]:
        opening = stimuli["framing"].format(name=item["name"])
        prompt = opening + "\n\n" + item[version] + "\n\n" + question

        for condition in prompts:
            for model in MODELS:
                for repeat in range(REPEATS):
                    reply, exact_model, stop_reason, usage = ask(model, prompts[condition], prompt)
                    record = {
                        "item": item["item_id"],
                        "version": version,
                        "condition": condition,
                        "model": model,
                        "exact_model": exact_model,
                        "repeat": repeat,
                        "reply": reply,
                        "stop_reason": stop_reason,
                        "usage": usage,
                        "request_sent": last_request["body"],
                    }
                    with open(OUTPUT, "a", encoding="utf-8") as file:
                        file.write(json.dumps(record, ensure_ascii=False) + "\n")

                    count = count + 1
                    print(count, item["name"], version, condition, model, reply[:5].split()[:1])