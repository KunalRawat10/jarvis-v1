from core.router import handle_request

examples = [

    "Open Notepad",

    "Open Chrome",

    "Open YouTube",

    "Search Python",

    "Calculate 12 + 5",

    "Remember my birthday",

    "Tell me a joke",

]

for sentence in examples:

    handled, response = handle_request(sentence)

    print(sentence)

    print("Handled:", handled)

    print("Response:", response)

    print("-" * 40)