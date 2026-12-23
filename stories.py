import json

with open("nbk_study1.json", encoding="utf-8") as file:
    stimuli = json.load(file)

question = """To what extent is he being true to the deepest, most essential aspects of his being?

Answer on a 9-point scale where 1 is "not at all" and 9 is "very much so".

Give the number, then explain your answer in one or two sentences."""

count = 0

for item in stimuli["moral_items"]:
    for version in ["version_a", "version_b"]:
        opening = stimuli["framing"].format(name=item["name"])
        prompt = opening + "\n\n" + item[version] + "\n\n" + question
        count = count + 1
        print(count, item["name"], version)

print()
print(prompt)