from core.memory.decision import decision_engine

messages = [

    "My name is Kunal.",

    "I like Python.",

    "2 + 2",

    "I'm building Jarvis.",

]

for message in messages:

    print()

    print(message)

    print()

    print(
        decision_engine.decide(
            message
        )
    )