from core.skills.intents import Intent

for intent in Intent:

    print(intent.name, "->", intent.value)