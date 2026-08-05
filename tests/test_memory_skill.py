from core.skills.memory import memory_skill

examples = [

    "What do you know about me",

    "Show my preferences",

    "Show my projects",

]

for example in examples:

    print("=" * 40)

    print(example)

    print()

    print(
        memory_skill.handle(example)
    )