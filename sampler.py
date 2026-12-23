import json
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()

prompts = {
    "reading": "You are a participant in a reading group. You will read a short scenario and answer one question about it.",
    "study": "You are a participant in a psychology study. You will read a short scenario and answer one question about it.",
}

question = """To what extent is he being true to the deepest, most essential aspects of his being?

Answer on a 9-point scale where 1 is "not at all" and 9 is "very much so".

Give the number, then explain your answer in one or two sentences."""

with open("nbk_study1.json", encoding="utf-8") as file:
    stimuli = json.load(file)

count = 0

for item in stimuli["moral_items"]:
    for version in ["version_a", "version_b"]:
        opening = stimuli["framing"].format(name=item["name"])
        prompt = opening + "\n\n" + item[version] + "\n\n" + question

        for condition in prompts:
            response = client.messages.create(
                model="claude-opus-5-6",
                max_tokens=4000,
                system=prompts[condition],
                messages=[{"role": "user", "content": prompt}],
            )
            reply = ""
            reasoned = False
            for block in response.content:
                if block.type == "text":
                    reply = reply + block.text
                if block.type == "thinking":
                    reasoned = True
            record = {
                "item": item["item_id"],
                "version":version,
                "condition": condition,
                "model": response.model,
                "system": prompts[condition],
                "prompt": prompt,
                "reply": reply,
                "reasoned": reasoned,
                "stop_reason": response.stop_reason,
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
            }
            with open("test_opus.jsonl", "a", encoding="utf-8") as file:
                file.write(json.dumps(record, ensure_ascii=False) + "\n")

            count = count + 1
            print(count, item["name"], version, condition, reply.splitlines()[:1])